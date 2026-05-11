"""
task_manager.py  —  Ruhum AI
Enhanced task / goal tracker with priorities, categories, and due dates.
All data stored locally in memory/tasks.json. No cloud services.
"""

import os, json
from datetime import datetime
from typing import Optional, List, Dict

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
TASKS_FILE = os.path.join(BASE_DIR, "memory", "tasks.json")

# Task priority levels
PRIORITIES = {"low": 1, "medium": 2, "high": 3}
PRIORITY_NAMES = {1: "low", 2: "medium", 3: "high"}

# Common task categories
CATEGORIES = ["work", "personal", "health", "learning", "home", "shopping"]


def _load() -> list:
    """Load tasks with corruption recovery."""
    if not os.path.exists(TASKS_FILE):
        return []
    
    try:
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        backup_path = TASKS_FILE + ".backup"
        try:
            if os.path.exists(TASKS_FILE):
                os.rename(TASKS_FILE, backup_path)
        except Exception:
            pass
        return []


def _save(tasks: list):
    """Save tasks with atomic writes."""
    os.makedirs(os.path.dirname(TASKS_FILE), exist_ok=True)
    temp_path = TASKS_FILE + ".tmp"
    
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, TASKS_FILE)
    except Exception as e:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass
        raise


class TaskManager:
    """Enhanced task management with priorities, categories, and due dates."""
    
    def get_all_tasks(self) -> List[Dict]:
        """Get all tasks."""
        return _load()

    def add_task(
        self,
        text: str,
        priority: str = "medium",
        category: str = "personal",
        due_date: Optional[str] = None
    ) -> Dict:
        """
        Add a task with optional priority, category, and due date.
        
        Args:
            text: Task description
            priority: "low", "medium", or "high"
            category: Task category
            due_date: ISO format date string (optional)
        
        Returns:
            Created task dict
        """
        if priority not in PRIORITIES:
            priority = "medium"
        
        tasks = _load()
        task_id = (max((t["id"] for t in tasks), default=0)) + 1
        
        task = {
            "id":         task_id,
            "text":       text,
            "priority":   priority,
            "category":   category,
            "due_date":   due_date,
            "completed":  False,
            "created_at": datetime.now().isoformat(),
        }
        
        tasks.append(task)
        _save(tasks)
        return task

    def complete_task(self, task_id: int) -> Dict:
        """Mark task as completed."""
        tasks = _load()
        for t in tasks:
            if t["id"] == task_id:
                t["completed"]    = True
                t["completed_at"] = datetime.now().isoformat()
                _save(tasks)
                return t
        return {"error": f"Task {task_id} not found"}

    def delete_task(self, task_id: int) -> Dict:
        """Delete a task."""
        tasks  = _load()
        new    = [t for t in tasks if t["id"] != task_id]
        if len(new) == len(tasks):
            return {"error": f"Task {task_id} not found"}
        _save(new)
        return {"deleted": task_id}
    
    def update_task(
        self,
        task_id: int,
        text: Optional[str] = None,
        priority: Optional[str] = None,
        category: Optional[str] = None,
        due_date: Optional[str] = None
    ) -> Dict:
        """Update task fields."""
        tasks = _load()
        
        for t in tasks:
            if t["id"] == task_id:
                if text:
                    t["text"] = text
                if priority and priority in PRIORITIES:
                    t["priority"] = priority
                if category:
                    t["category"] = category
                if due_date:
                    t["due_date"] = due_date
                
                _save(tasks)
                return t
        
        return {"error": f"Task {task_id} not found"}

    def get_pending(self) -> List[Dict]:
        """Get incomplete tasks sorted by priority and due date."""
        tasks = [t for t in _load() if not t.get("completed", False)]
        
        # Sort: high priority first, then by due date
        def sort_key(t):
            priority = PRIORITIES.get(t.get("priority", "medium"), 2)
            due = t.get("due_date") or "9999-12-31"
            return (-priority, due)  # Negative priority to sort descending
        
        return sorted(tasks, key=sort_key)

    def get_completed(self) -> List[Dict]:
        """Get completed tasks."""
        return [t for t in _load() if t.get("completed", False)]
    
    def get_by_category(self, category: str) -> List[Dict]:
        """Get tasks in a specific category."""
        return [
            t for t in _load()
            if t.get("category") == category and not t.get("completed", False)
        ]
    
    def get_by_priority(self, priority: str) -> List[Dict]:
        """Get tasks with specific priority."""
        if priority not in PRIORITIES:
            return []
        
        return [
            t for t in _load()
            if t.get("priority") == priority and not t.get("completed", False)
        ]
    
    def get_overdue(self) -> List[Dict]:
        """Get overdue tasks."""
        now = datetime.now().isoformat().split("T")[0]
        
        return [
            t for t in _load()
            if t.get("due_date") and t["due_date"] < now and not t.get("completed", False)
        ]
    
    def get_due_today(self) -> List[Dict]:
        """Get tasks due today."""
        today = datetime.now().isoformat().split("T")[0]
        
        return [
            t for t in _load()
            if t.get("due_date") == today and not t.get("completed", False)
        ]
    
    def get_stats(self) -> Dict:
        """Get task statistics."""
        tasks = _load()
        pending = [t for t in tasks if not t.get("completed", False)]
        completed = [t for t in tasks if t.get("completed", False)]
        
        return {
            "total": len(tasks),
            "pending": len(pending),
            "completed": len(completed),
            "by_category": self._count_by_field(pending, "category"),
            "by_priority": self._count_by_field(pending, "priority"),
            "overdue": len(self.get_overdue()),
            "due_today": len(self.get_due_today())
        }
    
    def _count_by_field(self, tasks: List[Dict], field: str) -> Dict[str, int]:
        """Count tasks by a specific field."""
        counts = {}
        for t in tasks:
            value = t.get(field, "unknown")
            counts[value] = counts.get(value, 0) + 1
        return counts
