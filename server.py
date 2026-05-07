"""
Ruhum AI - Main Flask Server
All paths are relative so the project runs directly from a USB pendrive.
"""

import os, sys
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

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
from logger import logger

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
        memory.extract_and_learn(message)        logger.info("Conversation saved and memory updated")
    return jsonify({"response": response, "emotion": emotion_detector.detect(message)})

# ── tasks ─────────────────────────────────────────────────────────────────────
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    return jsonify(task_manager.get_all_tasks())

@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    task = data.get("task", "").strip()
    if not task:
        return jsonify({"error": "Empty task"}), 400
    return jsonify(task_manager.add_task(task))

@app.route("/api/tasks/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    return jsonify(task_manager.complete_task(task_id))

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    return jsonify(task_manager.delete_task(task_id))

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

if __name__ == "__main__":
    print("\n" + "="*55)
    print("  Ruhum AI  —  Personal Offline Assistant")
    print("  Open  http://localhost:5000  in your browser")
    print("="*55 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
