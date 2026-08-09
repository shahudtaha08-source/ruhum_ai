# Ruhum AI — Personal Offline Assistant

A local AI assistant that runs from your machine with offline data storage and local LLM access.
No cloud required. Only your device stores your settings, chats, and documents.

---

## Quick Start (Windows)

### Recommended: Desktop Launcher
1. Install Python 3.10+ from https://python.org and add it to PATH.
2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Install Ollama from https://ollama.com and run:

```bash
ollama serve
```

4. Pull the required model:

```bash
ollama pull phi3
```

5. Install the desktop window dependency:

```bash
pip install pywebview
```

6. Launch RuhumAI with one click:

```bash
start_nashra.bat
```

This starts Ollama, launches the desktop app, and opens Nashra in a native window.

### Alternative: Browser Mode

1. Follow steps 1-4 above.
2. Start the server:

```bash
python server.py
```

3. Open your browser to http://localhost:5000

If the app reports the backend as offline, verify the server is running and that `GET /api/system/health` returns a `200` response.

---

## Optional Desktop Shortcut

To create a shortcut for one-click startup:

1. Right-click `start_nashra.bat` and choose **Create shortcut**.
2. Move the shortcut to your Desktop.
3. Double-click the shortcut to launch Nashra.

If Windows prompts for permission, choose **Run anyway**; no admin rights are required.

---

## Voice Features

Voice input and output are supported when enabled in settings.
Voice features require:
- microphone and speakers/headphones
- `speech_recognition` and `pyttsx3`
- optional PyAudio for STT

If PyAudio is unavailable, TTS still works and the assistant remains usable.

---

## Runtime Validation

Use `python diagnostic_test.py` for subsystem validation.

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
├── namaz_reminder.py        ← Prayer timing and reminders
├── task_manager.py          ← Task management
├── study_planner.py         ← Study planning
├── document_brain.py        ← Document storage and retrieval
├── desktop_launcher.py      ← Native desktop window launcher
├── diagnostic_test.py       ← Runtime subsystem checks
├── requirements.txt         ← Python dependencies
├── frontend/                ← Web UI assets
│   ├── index.html           ← Main UI with avatar system
│   ├── style.css            ← Responsive design and themes
│   ├── script.js            ← UI logic and settings
│   └── voice.js             ← Voice input/output handling
├── memory/                  ← Local persistent JSON data stores
├── plugins/                 ← Plugin architecture
├── core/                    ← Core utilities and intent routing
├── automation/              ← Safe automation actions
├── voice/                   ← Voice processing modules
├── config/                  ← Configuration settings
└── productivity/            ← Productivity tools
```

---

## Core Features

- 💬 Local chat with offline-context awareness
- 🧠 Memory persistence with safe summaries and cleanup
- � Document brain for storing and querying personal notes
- ✅ Task management with AI assistance
- 📚 Study planner with AI-generated schedules
- 🕌 Prayer reminders with IST timezone support
- 🎤 Optional voice I/O with TTS and STT support
- 🎨 Theme system with light/dark modes
- 📱 Mobile responsive design
- 🖥️ Native desktop app (Windows)
- 👤 Customizable assistant avatar and name
- 🔌 Plugin architecture for extensions
- 🛡️ Privacy-first, offline-only design

---

## Notes

- `memory/summaries.json` is created automatically by the system.
- All user data is stored inside the project folder.
- The assistant supports local-only operation when Ollama is running locally.
