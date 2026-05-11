"""
scheduler.py — RuhumAI Productivity Module
Lightweight local scheduler with simple recurring patterns.
No external scheduling libraries, pure JSON-based state.
"""

import os
import json
from datetime import datetime, timedelta
from typing import Optional, List, Dict

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEDULES_FILE = os.path.join(BASE_DIR, "memory", "schedules.json")


def _load_schedules() -> List[Dict]:
    """Load schedules from JSON."""
    if not os.path.exists(SCHEDULES_FILE):
        return []
    
    try:
        with open(SCHEDULES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        backup_path = SCHEDULES_FILE + ".backup"
        try:
            if os.path.exists(SCHEDULES_FILE):
                os.rename(SCHEDULES_FILE, backup_path)
        except Exception:
            pass
        return []


def _save_schedules(schedules: List[Dict]):
    """Save schedules with atomic writes."""
    os.makedirs(os.path.dirname(SCHEDULES_FILE), exist_ok=True)
    temp_path = SCHEDULES_FILE + ".tmp"
    
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(schedules, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, SCHEDULES_FILE)
    except Exception as e:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass
        raise


class Scheduler:
    """Simple local scheduler for recurring reminders."""
    
    # Supported patterns
    PATTERNS = {
        "once": "One-time schedule",
        "daily": "Every day at specified time",
        "weekly": "Every week on specified day",
        "weekdays": "Monday to Friday",
        "weekends": "Saturday and Sunday",
        "monthly": "Every month on specified day"
    }
    
    def create_schedule(
        self,
        reminder_text: str,
        pattern: str = "once",
        time_str: Optional[str] = None,
        day_of_week: Optional[int] = None,
        category: str = "scheduled"
    ) -> Dict:
        """
        Create a recurring schedule.
        
        Args:
            reminder_text: Text for the reminder
            pattern: one of PATTERNS keys
            time_str: Time in HH:MM format (e.g., "09:30")
            day_of_week: 0-6 (Monday-Sunday) for weekly patterns
            category: Reminder category
        
        Returns:
            Created schedule dict
        """
        if pattern not in self.PATTERNS:
            return {"error": f"Invalid pattern. Supported: {list(self.PATTERNS.keys())}"}
        
        schedules = _load_schedules()
        schedule_id = (max((s.get("id", 0) for s in schedules), default=0)) + 1
        
        schedule = {
            "id": schedule_id,
            "reminder_text": reminder_text,
            "pattern": pattern,
            "time_str": time_str or "08:00",
            "day_of_week": day_of_week,
            "category": category,
            "created_at": datetime.now().isoformat(),
            "active": True,
            "last_triggered": None
        }
        
        schedules.append(schedule)
        _save_schedules(schedules)
        return schedule
    
    def list_schedules(self, active_only: bool = True) -> List[Dict]:
        """List schedules."""
        schedules = _load_schedules()
        if active_only:
            schedules = [s for s in schedules if s.get("active", True)]
        return schedules
    
    def get_pending_reminders(self) -> List[Dict]:
        """
        Get schedules that should trigger now.
        Returns reminders to create based on active schedules.
        """
        schedules = _load_schedules()
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        current_day = now.weekday()  # 0 = Monday
        
        pending = []
        
        for schedule in schedules:
            if not schedule.get("active", True):
                continue
            
            pattern = schedule.get("pattern")
            last_triggered = schedule.get("last_triggered")
            scheduled_time = schedule.get("time_str", "08:00")
            
            # Check if we're at the right time
            if current_time != scheduled_time:
                continue
            
            # Check if already triggered today
            if last_triggered:
                last_date = last_triggered.split("T")[0]
                today = now.isoformat().split("T")[0]
                if last_date == today:
                    continue
            
            # Pattern matching
            should_trigger = False
            
            if pattern == "once":
                should_trigger = not last_triggered
            elif pattern == "daily":
                should_trigger = True
            elif pattern == "weekdays":
                should_trigger = current_day < 5  # Mon-Fri
            elif pattern == "weekends":
                should_trigger = current_day >= 5  # Sat-Sun
            elif pattern == "weekly":
                day = schedule.get("day_of_week")
                should_trigger = (current_day == day) if day is not None else False
            elif pattern == "monthly":
                day = schedule.get("day_of_week", 1)  # Default to 1st
                should_trigger = (now.day == day)
            
            if should_trigger:
                pending.append({
                    "schedule_id": schedule["id"],
                    "text": schedule["reminder_text"],
                    "category": schedule["category"],
                    "pattern": pattern
                })
                
                # Update last_triggered
                schedule["last_triggered"] = now.isoformat()
        
        if pending:
            _save_schedules(schedules)
        
        return pending
    
    def disable_schedule(self, schedule_id: int) -> Dict:
        """Disable a schedule without deleting it."""
        schedules = _load_schedules()
        
        for s in schedules:
            if s["id"] == schedule_id:
                s["active"] = False
                _save_schedules(schedules)
                return s
        
        return {"error": f"Schedule {schedule_id} not found"}
    
    def enable_schedule(self, schedule_id: int) -> Dict:
        """Enable a disabled schedule."""
        schedules = _load_schedules()
        
        for s in schedules:
            if s["id"] == schedule_id:
                s["active"] = True
                s["last_triggered"] = None  # Reset trigger history
                _save_schedules(schedules)
                return s
        
        return {"error": f"Schedule {schedule_id} not found"}
    
    def delete_schedule(self, schedule_id: int) -> Dict:
        """Delete a schedule."""
        schedules = _load_schedules()
        new_schedules = [s for s in schedules if s["id"] != schedule_id]
        
        if len(new_schedules) == len(schedules):
            return {"error": f"Schedule {schedule_id} not found"}
        
        _save_schedules(new_schedules)
        return {"deleted": schedule_id}
    
    def cleanup_old_executions(self, days_old: int = 7) -> int:
        """Clean up old execution history from schedules."""
        schedules = _load_schedules()
        now = datetime.now()
        threshold = now - timedelta(days=days_old)
        
        total_cleaned = 0
        
        for schedule in schedules:
            if "execution_history" in schedule and isinstance(schedule["execution_history"], list):
                original_count = len(schedule["execution_history"])
                # Keep only recent executions
                recent_executions = []
                for exec_record in schedule["execution_history"]:
                    try:
                        exec_time = datetime.fromisoformat(exec_record.get("timestamp", ""))
                        if exec_time > threshold:
                            recent_executions.append(exec_record)
                    except (ValueError, TypeError):
                        # Keep malformed records to avoid data loss
                        recent_executions.append(exec_record)
                
                schedule["execution_history"] = recent_executions
                total_cleaned += original_count - len(recent_executions)
        
        if total_cleaned > 0:
            _save_schedules(schedules)
        
        return total_cleaned
    
    def get_stats(self) -> Dict:
        """Get scheduler statistics."""
        schedules = _load_schedules()
        
        total = len(schedules)
        active = sum(1 for s in schedules if s.get("active", True))
        inactive = total - active
        
        # Pattern breakdown
        patterns = {}
        for s in schedules:
            pattern = s.get("pattern", "unknown")
            if pattern not in patterns:
                patterns[pattern] = 0
            patterns[pattern] += 1
        
        # Recent activity (last 24 hours)
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        recent_activity = 0
        
        for s in schedules:
            last_triggered = s.get("last_triggered")
            if last_triggered:
                try:
                    trigger_time = datetime.fromisoformat(last_triggered)
                    if trigger_time > yesterday:
                        recent_activity += 1
                except (ValueError, TypeError):
                    pass
        
        return {
            "total": total,
            "active": active,
            "inactive": inactive,
            "patterns": patterns,
            "recent_activity_24h": recent_activity
        }


# Module-level singleton
_scheduler = None

def get_scheduler() -> Scheduler:
    """Get or create scheduler singleton."""
    global _scheduler
    if _scheduler is None:
        _scheduler = Scheduler()
    return _scheduler
