# Ruhum AI — Personal Offline Assistant

A local AI assistant that runs from your machine with offline data storage and local LLM access.
No cloud required. Only your device stores your settings, chats, and documents.

---

## Quick Start (Windows)

### Option 1: Recommended Automated Setup
1. Double-click `install_requirements.bat` to install dependencies.
2. Double-click `run_setup_check.bat` to verify your system and launch files.
3. Double-click `start_ruhumai.bat` to open RuhumAI.

### Option 2: Manual Setup

1. Install Python 3.10+ from https://python.org and add it to PATH.
2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Verify your environment:

```bash
python setup_checker.py
```

4. Install Ollama from https://ollama.com and run:

```bash
ollama serve
```

5. Pull the required model:

```bash
ollama pull phi3
```

6. Start RuhumAI:

```bash
python server.py
```

7. Open your browser:

```text
http://localhost:5000
```

---

## Voice Mode

For optional voice input and output, use `launch_voice_mode.bat`.
Voice features require:
- microphone and speakers/headphones
- `speech_recognition` and `pyttsx3`
- optional PyAudio for STT

If PyAudio is unavailable, TTS still works and the assistant remains usable.

---

## Runtime Validation

Use `python setup_checker.py` to confirm dependencies, available directories, and Ollama connectivity.
Use `python diagnostic_test.py` for quick subsystem validation.

---

## System Stability & Maintenance

RuhumAI includes runtime stability features for long sessions:
- automatic maintenance every 4 hours
- chat history trimming to the latest 50 entries
- reminder and schedule cleanup
- log rotation when logs exceed 10 MB
- system diagnostics APIs

### Key monitoring endpoints

- `GET /api/system/health`
- `GET /api/system/diagnostics`
- `POST /api/system/maintenance`

---

## Backup & Recovery

RuhumAI stores critical data locally and can create offline backups.
Backup endpoints include:
- `POST /api/backup/create`
- `GET /api/backup/list`
- `POST /api/backup/restore`
- `POST /api/backup/cleanup`

Backup and restore are handled by `backup_manager.py`.

---

## Project Structure

```
RuhumAI/
├── server.py                ← Flask server and API gateway
├── assistant.py             ← AI prompt assembly and response logic
├── brain.py                 ← LLM communication layer
├── memory.py                ← Persistent local memory storage and retrieval
├── stability_manager.py     ← Long-session health and cleanup manager
├── backup_manager.py        ← Offline backup and restore support
├── setup_checker.py         ← Environment and dependency validator
├── diagnostic_test.py       ← Runtime subsystem checks
├── bootstrap.py             ← Portable startup validation helper
├── frontend/                ← Web UI assets
├── memory/                  ← Local persistent JSON data stores
├── plugins/                 ← Extend functionality with plugins
├── voice/                   ← Voice input/output support
├── config/                  ← Project configuration settings
└── tests/                   ← Validation and diagnostics tests
```

---

## Core Features

- 💬 Local chat with offline-context awareness
- 🧠 Memory persistence with safe summaries and cleanup
- 🔧 Stability monitoring for long-running sessions
- 🗂️ Productivity tools: tasks, reminders, study planning
- 🎤 Optional voice I/O with TTS and STT support
- 📦 Backup and recovery for local data stores
- 🔌 Plugin architecture for customizable extensions
- 🛡️ Privacy-first, offline-only design

---

## Notes

- `memory/summaries.json` is created automatically by the system.
- All user data is stored inside the project folder.
- The assistant supports local-only operation when Ollama is running locally.
