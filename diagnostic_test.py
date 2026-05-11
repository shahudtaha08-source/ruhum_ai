import json, sys, traceback
from brain import Brain
from memory import MemoryManager
from task_manager import TaskManager
from productivity import (
    get_reminder_manager,
    get_scheduler,
    get_workspace_manager,
    get_state_manager,
    get_notification_manager
)

def check_ollama_status():
    try:
        import requests
        r = requests.get('http://localhost:11434', timeout=5)
        return True, f"Ollama reachable, status code {r.status_code}"
    except Exception as e:
        return False, f"Ollama not reachable: {e}"

def test_phi3_model():
    try:
        import requests
        payload = {"model": "phi3:latest", "prompt": "Say hello", "stream": False}
        resp = requests.post('http://localhost:11434/api/generate', json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return True, data.get('response', '').strip()
    except Exception as e:
        return False, str(e)

def test_brain():
    brain = Brain()
    alive = brain.is_alive()
    response = brain.think('Hello, who are you?', '')
    return alive, response

def test_memory():
    mem = MemoryManager()
    mem.save_conversation('User test', 'Assistant reply')
    recent = mem.get_recent_conversations()
    recent_len = len(recent)
    # Test duplicate detection (not implemented yet, just placeholder)
    return recent_len

def test_tasks():
    """Test task manager functionality."""
    try:
        task_mgr = TaskManager()
        # Add task with priority and category
        task = task_mgr.add_task("Test task", priority="high", category="test")
        stats = task_mgr.get_stats()
        return True, stats
    except Exception as e:
        return False, str(e)

def test_reminders():
    """Test reminder manager functionality."""
    try:
        rem_mgr = get_reminder_manager()
        # Create a test reminder
        reminder = rem_mgr.create_reminder("Test reminder", category="test")
        stats = rem_mgr.get_stats()
        return True, stats
    except Exception as e:
        return False, str(e)

def test_scheduler():
    """Test scheduler functionality."""
    try:
        scheduler = get_scheduler()
        schedules = scheduler.list_schedules()
        stats = scheduler.get_stats()
        return True, stats
    except Exception as e:
        return False, str(e)

def test_workspaces():
    """Test workspace manager functionality."""
    try:
        ws_mgr = get_workspace_manager()
        workspaces = ws_mgr.list_workspaces()
        stats = ws_mgr.get_stats()
        return True, {
            "workspaces_available": len(workspaces),
            "stats": stats
        }
    except Exception as e:
        return False, str(e)

def test_state_manager():
    """Test state manager functionality."""
    try:
        state_mgr = get_state_manager()
        current_mode = state_mgr.get_current_mode()
        stats = state_mgr.get_session_stats()
        return True, {
            "current_mode": current_mode["mode"],
            "session_stats": stats
        }
    except Exception as e:
        return False, str(e)

def test_notifications():
    """Test notification manager functionality."""
    try:
        notif_mgr = get_notification_manager()
        stats = notif_mgr.get_stats()
        return True, stats
    except Exception as e:
        return False, str(e)

def run_all():
    results = {}
    results['ollama'] = check_ollama_status()
    results['phi3_model'] = test_phi3_model()
    results['brain'] = test_brain()
    results['memory'] = test_memory()
    results['tasks'] = test_tasks()
    results['reminders'] = test_reminders()
    results['scheduler'] = test_scheduler()
    results['workspaces'] = test_workspaces()
    results['state_manager'] = test_state_manager()
    results['notifications'] = test_notifications()
    print(json.dumps(results, indent=2))

if __name__ == '__main__':
    run_all()
