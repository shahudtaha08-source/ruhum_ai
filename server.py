"""
Ruhum AI - Main Flask Server
All paths are relative so the project runs directly from a USB pendrive.
"""

import os, sys
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import threading
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from brain import Brain
from memory import MemoryManager
from emotion import EmotionDetector
from assistant import Assistant
from study_planner import StudyPlanner
from namaz_reminder import NamazReminder
from task_manager import TaskManager
from document_brain import DocumentBrain
from plugin_manager import PluginManager
from core.intent_router import IntentRouter
from logger import logger, shutdown_logging
from voice.voice_manager import VoiceManager
from stability_manager import get_stability_manager
from productivity import (
    get_reminder_manager,
    get_scheduler,
    get_workspace_manager,
    get_state_manager,
    get_notification_manager
)
from backup_manager import get_backup_manager

app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "frontend"))
CORS(app)

brain            = Brain()
memory           = MemoryManager()
emotion_detector = EmotionDetector()
assistant        = Assistant(brain, memory, emotion_detector)
study_planner    = StudyPlanner(brain, memory)
namaz_reminder   = NamazReminder()
task_manager     = TaskManager()
document_brain   = DocumentBrain(brain)
plugin_manager   = PluginManager(brain, memory)
voice_manager    = VoiceManager()

# Productivity managers
reminder_manager    = get_reminder_manager()
scheduler           = get_scheduler()
workspace_manager   = get_workspace_manager()
state_manager       = get_state_manager()
notification_manager = get_notification_manager()

# Stability manager
stability_manager   = get_stability_manager()

# Backup manager
backup_manager      = get_backup_manager()

# Background maintenance thread
maintenance_thread = None
maintenance_running = False

def maintenance_worker():
    """Background maintenance worker thread."""
    global maintenance_running
    maintenance_running = True

    while maintenance_running:
        try:
            # Run maintenance every 4 hours
            stability_manager.run_maintenance()
            time.sleep(4 * 3600)  # 4 hours
        except Exception as e:
            logger.error(f"Maintenance thread error: {e}")
            time.sleep(300)  # Retry in 5 minutes on error

def start_maintenance_thread():
    """Start the background maintenance thread."""
    global maintenance_thread
    if maintenance_thread is None or not maintenance_thread.is_alive():
        maintenance_thread = threading.Thread(target=maintenance_worker, daemon=True)
        maintenance_thread.start()
        logger.info("Background maintenance thread started")

def stop_maintenance_thread():
    """Stop the background maintenance thread."""
    global maintenance_running
    maintenance_running = False
    if maintenance_thread and maintenance_thread.is_alive():
        maintenance_thread.join(timeout=5)
        logger.info("Background maintenance thread stopped")

# ── frontend ──────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(app.static_folder, filename)

# ── chat ─────────────────────────────────────────────────────────────────────
@app.route("/api/chat", methods=["POST"])
def chat():
    data    = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()
    if not message:
        return jsonify({"error": "Empty message"}), 400
    now = datetime.now()
    context = {"date": now.strftime("%A, %d %B %Y"), "time": now.strftime("%I:%M %p")}
    # Initialise IntentRouter once (lazy singleton)
    if not hasattr(app, "_router"):
        app._router = IntentRouter(assistant, plugin_manager)

    try:
        response = app._router.route(message, context)
    except Exception:
        logger.exception("IntentRouter failed, falling back to assistant.respond")
        response = assistant.respond(message, context)

    # Memory handling – only store the conversation if it wasn't a direct shortcut
    if response not in ["Hello! How can I help you today?", "You’re welcome!", "Got it.", "Goodbye! Have a great day."]:
        memory.save_conversation(message, response)
        memory.extract_and_learn(message)      
        logger.info("Conversation saved and memory updated")
        stability_manager.increment_conversation_count()
    return jsonify({"response": response, "emotion": emotion_detector.detect(message)})

# ── tasks ─────────────────────────────────────────────────────────────────────
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    status = request.args.get("status", "all").lower()
    category = request.args.get("category")
    priority = request.args.get("priority")
    if status == "pending":
        tasks = task_manager.get_pending()
    elif status == "completed":
        tasks = task_manager.get_completed()
    elif status == "overdue":
        tasks = task_manager.get_overdue()
    elif status == "today":
        tasks = task_manager.get_due_today()
    else:
        tasks = task_manager.get_all_tasks()

    if category:
        tasks = [t for t in tasks if t.get("category") == category]
    if priority:
        tasks = [t for t in tasks if t.get("priority") == priority]

    return jsonify({"tasks": tasks, "count": len(tasks)})

@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    priority = data.get("priority", "medium")
    category = data.get("category", "personal")
    due_date = data.get("due_date")

    if not text:
        return jsonify({"error": "Empty task text"}), 400

    task = task_manager.add_task(text, priority=priority, category=category, due_date=due_date)
    return jsonify(task), 201

@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    text = data.get("text")
    priority = data.get("priority")
    category = data.get("category")
    due_date = data.get("due_date")

    result = task_manager.update_task(task_id, text=text, priority=priority, category=category, due_date=due_date)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)

@app.route("/api/tasks/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    result = task_manager.complete_task(task_id)
    if "error" in result:
        return jsonify(result), 404

    # Optional local notification for completed tasks
    notification_manager.notify(
        f"Task completed: {result.get('text')}",
        notification_type="task_complete",
        priority="normal"
    )
    return jsonify(result)

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    result = task_manager.delete_task(task_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)

# ── study planner ─────────────────────────────────────────────────────────────
@app.route("/api/study", methods=["POST"])
def study():
    data    = request.get_json(silent=True) or {}
    subject = data.get("subject", "").strip()
    days    = int(data.get("days", 7))
    if not subject:
        return jsonify({"error": "No subject provided"}), 400
    return jsonify({"plan": study_planner.generate_plan(subject, days)})

# ── namaz ─────────────────────────────────────────────────────────────────────
@app.route("/api/namaz", methods=["GET"])
def namaz():
    return jsonify(namaz_reminder.get_reminder())

# ── documents ─────────────────────────────────────────────────────────────────
@app.route("/api/document", methods=["POST"])
def upload_document():
    data    = request.get_json(silent=True) or {}
    content = data.get("content", "").strip()
    name    = data.get("name", "document").strip()
    if not content:
        return jsonify({"error": "Empty document"}), 400
    return jsonify(document_brain.store(name, content))

@app.route("/api/document/ask", methods=["POST"])
def ask_document():
    data     = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    if not question:
        return jsonify({"error": "No question"}), 400
    return jsonify({"answer": document_brain.ask(question)})

# ── plugins ───────────────────────────────────────────────────────────────────
@app.route("/api/plugins", methods=["GET"])
def list_plugins():
    return jsonify({"plugins": plugin_manager.list_plugins()})

@app.route("/api/plugins/<name>/run", methods=["POST"])
def run_plugin(name):
    data  = request.get_json(silent=True) or {}
    query = data.get("query", "")
    return jsonify({"result": plugin_manager.run(name, query)})

# ── memory ────────────────────────────────────────────────────────────────────
@app.route("/api/memory", methods=["GET"])
def get_memory():
    return jsonify(memory.get_long_term())

@app.route("/api/memory/clear", methods=["POST"])
def clear_memory():
    memory.clear_short_term()
    return jsonify({"status": "Short-term memory cleared"})

# ── notifications ─────────────────────────────────────────────────────────────
@app.route("/api/notifications", methods=["GET"])
def list_notifications():
    notifications = notification_manager.get_unread()
    return jsonify({"notifications": notifications, "count": len(notifications), "stats": notification_manager.get_stats()})

@app.route("/api/notifications/<int:notification_id>/read", methods=["POST"])
def read_notification(notification_id):
    result = notification_manager.mark_as_read(notification_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)

@app.route("/api/notifications/clear", methods=["POST"])
def clear_notifications():
    data = request.get_json(silent=True) or {}
    days = int(data.get("days", 7))
    result = notification_manager.clear_old_notifications(days)
    return jsonify(result)

# ── voice ──────────────────────────────────────────────────────────────────────

@app.route("/api/voice/status", methods=["GET"])
def voice_status():
    """Get voice system status."""
    status = voice_manager.get_voice_status()
    return jsonify(status)

@app.route("/api/voice/enable", methods=["POST"])
def enable_voice():
    """Enable voice mode."""
    success = voice_manager.enable_voice_mode()
    return jsonify({"enabled": success})

@app.route("/api/voice/disable", methods=["POST"])
def disable_voice():
    """Disable voice mode."""
    voice_manager.disable_voice_mode()
    return jsonify({"disabled": True})

@app.route("/api/voice/interact", methods=["POST"])
def voice_interact():
    """Complete voice interaction cycle."""
    if not voice_manager.is_voice_enabled():
        return jsonify({"error": "Voice mode not enabled"}), 400

    success, response, user_text = voice_manager.voice_interaction_cycle(assistant)
    return jsonify({
        "success": success,
        "response": response,
        "user_text": user_text
    })


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCTIVITY ENDPOINTS — Reminders, Tasks, Workspaces, State Management
# ═══════════════════════════════════════════════════════════════════════════════

# ─── REMINDERS ─────────────────────────────────────────────────────────────────
@app.route("/api/reminders", methods=["GET"])
def get_reminders():
    """List all reminders with optional filtering."""
    category = request.args.get("category")
    include_completed = request.args.get("completed", "false").lower() == "true"
    reminders = reminder_manager.list_reminders(
        category=category,
        include_completed=include_completed
    )
    return jsonify({
        "reminders": reminders,
        "count": len(reminders),
        "stats": reminder_manager.get_stats()
    })


@app.route("/api/reminders", methods=["POST"])
def create_reminder():
    """Create a new reminder."""
    data = request.json or {}
    text = data.get("text", "").strip()
    due_time = data.get("due_time")
    category = data.get("category", "general")
    
    if not text:
        return jsonify({"error": "Reminder text required"}), 400
    
    reminder = reminder_manager.create_reminder(text, due_time, category)
    return jsonify(reminder), 201


@app.route("/api/reminders/<int:reminder_id>/complete", methods=["POST"])
def complete_reminder(reminder_id):
    """Mark reminder as completed."""
    result = reminder_manager.complete_reminder(reminder_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


@app.route("/api/reminders/<int:reminder_id>/snooze", methods=["POST"])
def snooze_reminder(reminder_id):
    """Snooze a reminder."""
    data = request.json or {}
    minutes = data.get("minutes", 15)
    result = reminder_manager.snooze_reminder(reminder_id, minutes)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


@app.route("/api/reminders/<int:reminder_id>", methods=["DELETE"])
def delete_reminder(reminder_id):
    """Delete a reminder."""
    result = reminder_manager.remove_reminder(reminder_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


@app.route("/api/reminders/due", methods=["GET"])
def get_due_reminders():
    """Get reminders that are due now."""
    due = reminder_manager.get_due_reminders()
    return jsonify({
        "due_reminders": due,
        "count": len(due)
    })


# ─── SCHEDULER ──────────────────────────────────────────────────────────────────
@app.route("/api/schedules", methods=["GET"])
def get_schedules():
    """List all schedules."""
    active_only = request.args.get("active", "true").lower() == "true"
    schedules = scheduler.list_schedules(active_only=active_only)
    return jsonify({
        "schedules": schedules,
        "count": len(schedules),
        "stats": scheduler.get_stats()
    })


@app.route("/api/schedules", methods=["POST"])
def create_schedule():
    """Create a new recurring schedule."""
    data = request.json or {}
    text = data.get("text", "").strip()
    pattern = data.get("pattern", "once")
    time_str = data.get("time", "08:00")
    category = data.get("category", "scheduled")
    
    if not text:
        return jsonify({"error": "Schedule text required"}), 400
    
    result = scheduler.create_schedule(text, pattern, time_str, category=category)
    if "error" in result:
        return jsonify(result), 400
    return jsonify(result), 201


@app.route("/api/schedules/<int:schedule_id>/enable", methods=["POST"])
def enable_schedule(schedule_id):
    """Enable a disabled schedule."""
    result = scheduler.enable_schedule(schedule_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


@app.route("/api/schedules/<int:schedule_id>/disable", methods=["POST"])
def disable_schedule(schedule_id):
    """Disable a schedule."""
    result = scheduler.disable_schedule(schedule_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


@app.route("/api/schedules/<int:schedule_id>", methods=["DELETE"])
def delete_schedule(schedule_id):
    """Delete a schedule."""
    result = scheduler.delete_schedule(schedule_id)
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


# ─── WORKSPACES ────────────────────────────────────────────────────────────────
@app.route("/api/workspaces", methods=["GET"])
def list_workspaces():
    """List available workspaces."""
    workspaces = workspace_manager.list_workspaces()
    return jsonify({
        "workspaces": workspaces,
        "count": len(workspaces),
        "stats": workspace_manager.get_stats()
    })


@app.route("/api/workspaces/<workspace_id>", methods=["GET"])
def get_workspace(workspace_id):
    """Get workspace details."""
    workspace = workspace_manager.get_workspace(workspace_id)
    if not workspace:
        return jsonify({"error": f"Workspace '{workspace_id}' not found"}), 404
    return jsonify(workspace)


@app.route("/api/workspaces/<workspace_id>/launch", methods=["POST"])
def launch_workspace(workspace_id):
    """Launch a workspace."""
    data = request.json or {}
    result = workspace_manager.launch_workspace(
        workspace_id,
        open_folders=data.get("open_folders", True),
        launch_apps=data.get("launch_apps", True)
    )
    if "error" in result:
        return jsonify(result), 404
    return jsonify(result)


# ─── STATE MANAGEMENT ──────────────────────────────────────────────────────────
@app.route("/api/mode", methods=["GET"])
def get_current_mode():
    """Get current productivity mode."""
    mode = state_manager.get_current_mode()
    return jsonify(mode)


@app.route("/api/mode", methods=["POST"])
def set_mode():
    """Set productivity mode."""
    data = request.json or {}
    mode = data.get("mode", "normal")
    result = state_manager.set_mode(mode)
    if "error" in result:
        return jsonify(result), 400
    return jsonify(result), 201


@app.route("/api/mode/focus/enable", methods=["POST"])
def enable_focus_mode():
    """Enable deep focus mode."""
    data = request.json or {}
    duration = data.get("duration_minutes", 60)
    result = state_manager.enable_focus_mode(duration)
    return jsonify(result)


@app.route("/api/mode/focus/disable", methods=["POST"])
def disable_focus_mode():
    """Disable focus mode."""
    result = state_manager.disable_focus_mode()
    return jsonify(result)


@app.route("/api/session/stats", methods=["GET"])
def get_session_stats():
    """Get current session statistics."""
    stats = state_manager.get_session_stats()
    return jsonify(stats)


# ─── PRODUCTIVITY STATISTICS ───────────────────────────────────────────────────
@app.route("/api/productivity/stats", methods=["GET"])
def get_productivity_stats():
    """Get comprehensive productivity statistics."""
    return jsonify({
        "tasks": task_manager.get_stats(),
        "reminders": reminder_manager.get_stats(),
        "schedules": scheduler.get_stats(),
        "workspaces": workspace_manager.get_stats(),
        "session": state_manager.get_session_stats(),
        "notifications": notification_manager.get_stats()
    })


# ─── DIAGNOSTICS ───────────────────────────────────────────────────────────────
@app.route("/api/productivity/health", methods=["GET"])
def productivity_health():
    """Check health of all productivity systems."""
    try:
        health = {
            "reminders": "ok" if reminder_manager.get_stats()["total"] >= 0 else "error",
            "scheduler": "ok" if scheduler.get_stats()["total"] >= 0 else "error",
            "workspaces": "ok" if workspace_manager.get_stats()["total_workspaces"] >= 0 else "error",
            "state_manager": "ok" if state_manager.get_current_mode() else "error",
            "notifications": "ok" if notification_manager.get_stats()["total"] >= 0 else "error"
        }
        return jsonify({
            "health": health,
            "all_ok": all(v == "ok" for v in health.values())
        })
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({"error": str(e), "all_ok": False}), 500


# ─── STABILITY & SYSTEM DIAGNOSTICS ────────────────────────────────────────────
@app.route("/api/system/diagnostics", methods=["GET"])
def system_diagnostics():
    """Get comprehensive system diagnostics."""
    try:
        diagnostics = stability_manager.get_diagnostics()

        # Add productivity system status
        diagnostics["productivity"] = {
            "reminders": reminder_manager.get_stats(),
            "scheduler": scheduler.get_stats(),
            "workspaces": workspace_manager.get_stats(),
            "notifications": notification_manager.get_stats(),
            "state": state_manager.get_current_mode()
        }

        # Add voice system status
        diagnostics["voice"] = voice_manager.get_voice_status()

        return jsonify(diagnostics)
    except Exception as e:
        logger.error(f"Diagnostics error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/system/maintenance", methods=["POST"])
def run_maintenance():
    """Run system maintenance tasks."""
    try:
        results = stability_manager.run_maintenance()

        # Log maintenance results
        if any(results.get(k, False) for k in ["chat_trimmed", "reminders_cleaned", "schedules_cleaned", "logs_rotated"]):
            logger.info(f"Maintenance completed: {results}")

        return jsonify(results)
    except Exception as e:
        logger.error(f"Maintenance error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/system/health", methods=["GET"])
def system_health():
    """Get overall system health status."""
    try:
        memory_usage = stability_manager.get_memory_usage()
        file_sizes = stability_manager.get_file_sizes()

        # Determine health status
        health_status = "good"
        issues = []

        # Check memory usage
        if isinstance(memory_usage, dict) and "percent" in memory_usage:
            if memory_usage["percent"] > 85:
                health_status = "critical"
                issues.append("High memory usage")
            elif memory_usage["percent"] > 70:
                health_status = "warning"
                issues.append("Elevated memory usage")

        # Check file sizes
        if file_sizes.get("app_log", 0) > 15:  # Over 15MB
            health_status = "warning"
            issues.append("Large log file")

        if file_sizes.get("chat_memory", 0) > 5:  # Over 5MB
            health_status = "warning"
            issues.append("Large chat history")

        # Check productivity systems
        prod_health_response = productivity_health()
        if prod_health_response.status_code != 200:
            health_status = "error"
            issues.append("Productivity systems unhealthy")

        return jsonify({
            "status": health_status,
            "issues": issues,
            "uptime_hours": stability_manager.get_uptime(),
            "memory_usage": memory_usage,
            "file_sizes_mb": file_sizes,
            "last_maintenance": stability_manager.last_cleanup
        })
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return jsonify({
            "status": "error",
            "issues": [str(e)],
            "uptime_hours": stability_manager.get_uptime() if hasattr(stability_manager, 'get_uptime') else 0
        }), 500


# ─── BACKUP & RECOVERY ──────────────────────────────────────────────────────
@app.route("/api/backup/create", methods=["POST"])
def create_backup():
    """Create a backup of critical data."""
    try:
        data = request.get_json(silent=True) or {}
        name = data.get("name")
        
        result = backup_manager.create_backup(name)
        
        if result["success"]:
            logger.info(f"Backup created: {result['backup_path']}")
            return jsonify(result)
        else:
            return jsonify(result), 500
    except Exception as e:
        logger.error(f"Backup creation error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/backup/list", methods=["GET"])
def list_backups():
    """List available backups."""
    try:
        backups = backup_manager.list_backups()
        return jsonify({"backups": backups})
    except Exception as e:
        logger.error(f"Backup list error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/backup/restore", methods=["POST"])
def restore_backup():
    """Restore from a backup."""
    try:
        data = request.get_json(silent=True) or {}
        backup_name = data.get("name")
        dry_run = data.get("dry_run", False)
        
        if not backup_name:
            return jsonify({"success": False, "error": "Backup name required"}), 400
        
        result = backup_manager.restore_backup(backup_name, dry_run)
        
        if result["success"]:
            logger.info(f"Backup restored: {backup_name} (dry_run: {dry_run})")
            return jsonify(result)
        else:
            return jsonify(result), 400
    except Exception as e:
        logger.error(f"Backup restore error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/backup/cleanup", methods=["POST"])
def cleanup_backups():
    """Clean up old backups."""
    try:
        removed = backup_manager.cleanup_old_backups()
        logger.info(f"Backup cleanup: {removed} old backups removed")
        return jsonify({"removed": removed})
    except Exception as e:
        logger.error(f"Backup cleanup error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == "__main__":
    print("\n" + "="*55)
    print("  Ruhum AI  —  Personal Offline Assistant")
    print("  Open  http://localhost:5000  in your browser")
    print("="*55 + "\n")

    # Start background maintenance
    start_maintenance_thread()

    notification_manager.notify(
        "RuhumAI is starting. Productivity systems are ready.",
        notification_type="startup_info",
        priority="low"
    )
    try:
        app.run(host="0.0.0.0", port=5000, debug=False)
    except KeyboardInterrupt:
        logger.info("Server shutdown requested")
    except Exception as e:
        logger.error(f"Server error: {e}")
        notification_manager.notify(
            f"Server error: {e}",
            notification_type="startup_error",
            priority="critical"
        )
    finally:
        # Stop maintenance thread
        stop_maintenance_thread()
        shutdown_logging()
        logger.info("RuhumAI shutdown complete")
