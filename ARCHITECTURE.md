# RuhumAI System Architecture

## Overview

RuhumAI is a modular offline-first assistant with a clean separation between core AI, data persistence, productivity workflows, voice I/O, and system stability.

## Architecture Principles

- Offline-first: local data storage and local LLM inference
- Modular components: clear ownership for each subsystem
- Privacy-first: data never leaves the device
- Stability-first: long-running sessions should remain reliable

## Key Layers

### 1. Core Server Layer
- `server.py`: Flask API gateway and application entry point
- Routes cover chat, tasks, reminders, voice, backups, diagnostics, and productivity
- Supports frontend access at `http://localhost:5000`

### 2. Intelligence Layer
- `assistant.py`: prompt construction, memory-aware responses, and local AI reasoning
- `brain.py`: external LLM provider integration via Ollama
- `core/model_provider.py`: request/response abstraction for models

### 3. Memory Layer
- `memory.py`: durable JSON storage for chat history, assistant memory, and conversation summaries
- `memory/`: persistent files used by the assistant
- Atomic file writes and recovery guards protect against corruption

### 4. Productivity Layer
- `task_manager.py`: personal task and todo management
- `productivity/reminders.py`: reminder creation and alert scheduling
- `productivity/scheduler.py`: recurring schedule support
- `productivity/notifications.py`: local notification tracking
- `study_planner.py`: AI-generated study schedules

### 5. Voice Layer
- `voice/voice_manager.py`: speech-to-text and text-to-speech coordination
- Voice mode is optional; STT requires PyAudio while TTS remains available on most systems

### 6. Stability & Maintenance
- `stability_manager.py`: memory pressure tracking, file cleanup, log rotation, and diagnostics
- `backup_manager.py`: ZIP backups, restore, and cleanup
- `setup_checker.py`: environment validation
- `diagnostic_test.py`: runtime subsystem checks

### 7. Plugin Layer
- `plugin_manager.py`: plugin discovery, validation, and execution
- Plugins must define `PLUGIN_NAME`, `PLUGIN_DESCRIPTION`, and `run(query, brain, memory)`

## Data Flow

1. User input arrives via the frontend or API.
2. `server.py` routes the request and decides whether to use chat, tasks, reminders, or voice.
3. If the assistant is involved, `assistant.py` gathers memory context and sends a request through `brain.py`.
4. Responses are returned to the web UI, and memory or productivity managers update local JSON stores.
5. `stability_manager.py` runs periodic cleanup and diagnostics to ensure long-session stability.

## Diagnostics & Health

- `GET /api/system/health`: overall system health status
- `GET /api/system/diagnostics`: detailed runtime diagnostics
- `POST /api/system/maintenance`: force a maintenance cycle

## Notes

- The system currently requires a local Ollama service and model for language generation.
- All persistent state is stored in the `memory/` directory.
- The assistant is designed to be portable across Windows, Linux, and macOS when the dependencies are installed.
