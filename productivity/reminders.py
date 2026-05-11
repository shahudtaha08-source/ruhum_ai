"""
reminders.py — RuhumAI Productivity Module
Lightweight local reminder system with JSON persistence.
No cloud services, no external dependencies.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REMINDERS_FILE = os.path.join(BASE_DIR, "memory", "reminders.json")


def _load_reminders() -> List[Dict]:
    """Load reminders from JSON with error recovery."""
    if not os.path.exists(REMINDERS_FILE):
        return []
    
    try:
        with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        # Corruption recovery
        backup_path = REMINDERS_FILE + ".backup"
        try:
            if os.path.exists(REMINDERS_FILE):
                os.rename(REMINDERS_FILE, backup_path)
        except Exception:
            pass
        return []


def _save_reminders(reminders: List[Dict]):
    """Save reminders with atomic writes."""
    os.makedirs(os.path.dirname(REMINDERS_FILE), exist_ok=True)
    temp_path = REMINDERS_FILE + ".tmp"
    
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(reminders, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, REMINDERS_FILE)
    except Exception as e:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass
        raise


class ReminderManager:
    """Lightweight local reminder management."""
    
    def create_reminder(
        self,
        text: str,
        due_time: Optional[str] = None,
        category: str = "general"
    ) -> Dict:
        """
        Create a reminder.
        
        Args:
            text: Reminder text
            due_time: ISO format datetime string (optional)
            category: Reminder category (work, personal, health, etc.)
        
        Returns:
            Created reminder dict
        """
        reminders = _load_reminders()
        
        reminder_id = (max((r.get("id", 0) for r in reminders), default=0)) + 1
        
        reminder = {
            "id": reminder_id,
            "text": text,
            "due_time": due_time,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "completed": False,
            "snoozed_until": None
        }
        
        reminders.append(reminder)
        _save_reminders(reminders)
        return reminder
    
    def list_reminders(
        self,
        category: Optional[str] = None,
        include_completed: bool = False
    ) -> List[Dict]:
        """
        List reminders with optional filtering.
        
        Args:
            category: Filter by category
            include_completed: Include completed reminders
        
        Returns:
            List of reminders
        """
        reminders = _load_reminders()
        
        # Filter
        filtered = reminders
        if not include_completed:
            filtered = [r for r in filtered if not r.get("completed", False)]
        if category:
            filtered = [r for r in filtered if r.get("category") == category]
        
        # Sort by due_time
        def sort_key(r):
            due = r.get("due_time")
            if not due:
                return (1, "")  # Unprioritized go to end
            return (0, due)
        
        return sorted(filtered, key=sort_key)
    
    def get_due_reminders(self) -> List[Dict]:
        """Get reminders that are due now or overdue."""
        reminders = _load_reminders()
        now = datetime.now().isoformat()
        
        due = []
        for r in reminders:
            if r.get("completed"):
                continue
            
            due_time = r.get("due_time")
            if not due_time:
                continue
            
            snoozed_until = r.get("snoozed_until")
            if snoozed_until and snoozed_until > now:
                continue
            
            if due_time <= now:
                due.append(r)
        
        return sorted(due, key=lambda r: r.get("due_time", ""))
    
    def complete_reminder(self, reminder_id: int) -> Dict:
        """Mark reminder as completed."""
        reminders = _load_reminders()
        
        for r in reminders:
            if r["id"] == reminder_id:
                r["completed"] = True
                r["completed_at"] = datetime.now().isoformat()
                _save_reminders(reminders)
                return r
        
        return {"error": f"Reminder {reminder_id} not found"}    
    def snooze_reminder(self, reminder_id: int, minutes: int = 15) -> Dict:
        """Snooze a reminder for specified minutes."""
        reminders = _load_reminders()
        
        for r in reminders:
            if r.get("id") == reminder_id:
                snooze_until = datetime.now() + timedelta(minutes=minutes)
                r["snoozed_until"] = snooze_until.isoformat()
                _save_reminders(reminders)
                return r
        
        return {"error": f"Reminder {reminder_id} not found"}
    
    def remove_reminder(self, reminder_id: int) -> Dict:
        """Remove a reminder completely."""
        reminders = _load_reminders()
        
        for i, r in enumerate(reminders):
            if r.get("id") == reminder_id:
                removed = reminders.pop(i)
                _save_reminders(reminders)
                return removed
        
        return {"error": f"Reminder {reminder_id} not found"}
    
    def cleanup_old_reminders(self, days_old: int = 30) -> int:
        """Remove completed reminders older than specified days."""
        reminders = _load_reminders()
        now = datetime.now()
        threshold = now - timedelta(days=days_old)
        
        original_count = len(reminders)
        filtered = []
        
        for r in reminders:
            if r.get("completed", False):
                completed_at = r.get("completed_at", r.get("created_at", ""))
                try:
                    completed_time = datetime.fromisoformat(completed_at)
                    if completed_time > threshold:
                        filtered.append(r)  # Keep recent completed
                except (ValueError, TypeError):
                    filtered.append(r)  # Keep if can't parse
            else:
                filtered.append(r)  # Keep incomplete
        
        if len(filtered) < original_count:
            _save_reminders(filtered)
            return original_count - len(filtered)
        
        return 0
    
    def get_stats(self) -> Dict:
        """Get reminder statistics."""
        reminders = _load_reminders()
        
        total = len(reminders)
        completed = sum(1 for r in reminders if r.get("completed", False))
        pending = total - completed
        overdue = len(self.get_due_reminders())
        
        # Category breakdown
        categories = {}
        for r in reminders:
            cat = r.get("category", "general")
            if cat not in categories:
                categories[cat] = {"total": 0, "completed": 0, "pending": 0}
            categories[cat]["total"] += 1
            if r.get("completed", False):
                categories[cat]["completed"] += 1
            else:
                categories[cat]["pending"] += 1
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "overdue": overdue,
            "categories": categories
        }    
    def snooze_reminder(self, reminder_id: int, minutes: int = 15) -> Dict:
        """Snooze a reminder for specified minutes."""
        reminders = _load_reminders()
        
        for r in reminders:
            if r["id"] == reminder_id:
                snooze_until = datetime.now() + timedelta(minutes=minutes)
                r["snoozed_until"] = snooze_until.isoformat()
                _save_reminders(reminders)
                return r
        
        return {"error": f"Reminder {reminder_id} not found"}
    
    def remove_reminder(self, reminder_id: int) -> Dict:
        """Delete a reminder."""
        reminders = _load_reminders()
        new_reminders = [r for r in reminders if r["id"] != reminder_id]
        
        if len(new_reminders) == len(reminders):
            return {"error": f"Reminder {reminder_id} not found"}
        
        _save_reminders(new_reminders)
        return {"deleted": reminder_id}
    
    def get_stats(self) -> Dict:
        """Get reminder statistics."""
        reminders = _load_reminders()
        
        return {
            "total": len(reminders),
            "active": len([r for r in reminders if not r.get("completed")]),
            "completed": len([r for r in reminders if r.get("completed")]),
            "due_now": len(self.get_due_reminders()),
            "by_category": self._count_by_category(reminders)
        }
    
    def _count_by_category(self, reminders: List[Dict]) -> Dict[str, int]:
        """Count reminders by category."""
        counts = {}
        for r in reminders:
            cat = r.get("category", "general")
            counts[cat] = counts.get(cat, 0) + 1
        return counts


# Module-level singleton
_reminder_manager = None

def get_reminder_manager() -> ReminderManager:
    """Get or create reminder manager singleton."""
    global _reminder_manager
    if _reminder_manager is None:
        _reminder_manager = ReminderManager()
    return _reminder_manager
