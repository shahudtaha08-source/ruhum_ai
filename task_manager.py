"""
task_manager.py  —  Ruhum AI
Daily task / goal tracker. All data stored in memory/tasks.json.
"""

import os, json
from datetime import datetime

BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
TASKS_FILE = os.path.join(BASE_DIR, "memory", "tasks.json")


def _load() -> list:
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save(tasks: list):
    os.makedirs(os.path.dirname(TASKS_FILE), exist_ok=True)
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2, ensure_ascii=False)


class TaskManager:
    def get_all_tasks(self) -> list:
        return _load()

    def add_task(self, text: str) -> dict:
        tasks = _load()
        task_id = (max((t["id"] for t in tasks), default=0)) + 1
        task = {
            "id":         task_id,
            "text":       text,
            "completed":  False,
            "created_at": datetime.now().isoformat(),
        }
        tasks.append(task)
        _save(tasks)
        return task

    def complete_task(self, task_id: int) -> dict:
        tasks = _load()
        for t in tasks:
            if t["id"] == task_id:
                t["completed"]    = True
                t["completed_at"] = datetime.now().isoformat()
                _save(tasks)
                return t
        return {"error": f"Task {task_id} not found"}

    def delete_task(self, task_id: int) -> dict:
        tasks  = _load()
        new    = [t for t in tasks if t["id"] != task_id]
        if len(new) == len(tasks):
            return {"error": f"Task {task_id} not found"}
        _save(new)
        return {"deleted": task_id}

    def get_pending(self) -> list:
        return [t for t in _load() if not t["completed"]]

    def get_completed(self) -> list:
        return [t for t in _load() if t["completed"]]
