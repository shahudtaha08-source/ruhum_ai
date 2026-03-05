# Ruhum AI — Personal Offline Assistant

A complete, fully offline AI assistant that runs directly from a USB pendrive.
No internet required. All data stays inside this folder.

---

## Quick Start

### 1 · Install Python (if not already installed)
Download Python 3.10+ from https://python.org  
> On Windows, check **"Add Python to PATH"** during installation.

### 2 · Install Python dependencies
Open a terminal **inside the RuhumAI folder** and run:
```
pip install -r requirements.txt
```

### 3 · Install Ollama
- Windows / Mac: https://ollama.com/download
- Linux: `curl -fsSL https://ollama.com/install.sh | sh`

### 4 · Pull the Llama3 model
```
ollama pull llama3
```
(~4 GB download — do this once.)

### 5 · Start Ollama (keep it running)
```
ollama serve
```

### 6 · Start Ruhum AI
In a second terminal, inside the RuhumAI folder:
```
python server.py
```

### 7 · Open in browser
```
http://localhost:5000
```
On **mobile** (same Wi-Fi), replace `localhost` with your computer's local IP, e.g.:
```
http://192.168.1.100:5000
```

---

## Project Structure

```
RuhumAI/
├── server.py          ← Flask web server (entry point)
├── brain.py           ← Ollama / Llama3 communication
├── memory.py          ← Short + long-term memory
├── emotion.py         ← Emotion detection
├── assistant.py       ← Main assistant logic
├── study_planner.py   ← AI study schedule generator
├── namaz_reminder.py  ← Islamic prayer reminders
├── task_manager.py    ← Daily task tracker
├── document_brain.py  ← Local document Q&A
├── plugin_manager.py  ← Auto-loading plugin system
│
├── frontend/
│   ├── index.html     ← Main UI
│   ├── style.css      ← Dark theme design
│   ├── script.js      ← All UI interactions
│   └── voice.js       ← Speech-to-Text + Text-to-Speech
│
├── memory/
│   ├── chat_memory.json       ← Last 10 conversations
│   ├── assistant_memory.json  ← User name, interests, goals
│   ├── knowledge_memory.json  ← Stored documents
│   └── tasks.json             ← Daily tasks
│
├── plugins/
│   └── example_plugin.py      ← Health assistant plugin
│
├── requirements.txt
└── README.md
```

---

## Features

| Feature | Description |
|---|---|
| 💬 Chat | Full AI conversation with memory |
| 🧠 Self-learning | Automatically remembers your name, interests, goals |
| 😊 Emotion detection | Adapts tone based on how you feel |
| ✅ Task Manager | Create, complete, delete daily tasks |
| 📚 Study Planner | AI-generated study schedules |
| 🕌 Prayer Reminders | Islamic prayer times + daily guidance |
| 📄 Document Brain | Store notes and ask questions about them |
| 🎤 Voice I/O | Speech-to-text input + text-to-speech replies |
| 🔌 Plugins | Drop `.py` files in `/plugins` to extend functionality |

---

## Adding Plugins

1. Copy `plugins/example_plugin.py` to a new file in the `plugins/` folder.
2. Set `PLUGIN_NAME = "your_plugin_name"` at the top.
3. Implement `def run(query, brain, memory) -> str:`.
4. The plugin loads automatically — no restart needed.

---

## USB Pendrive Notes

- All file paths are **relative** — the project is fully portable.
- Never writes outside the `RuhumAI/` folder.
- Works on Windows, Linux, and macOS.
- Ollama must be installed on the **host computer** (not on the pendrive).

---

## Privacy

- 100% offline — zero telemetry, zero cloud, zero internet.
- All conversations, memory, and documents stay in the `memory/` folder.
- To wipe all data: delete the contents of `memory/`.
