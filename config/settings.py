import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# Model settings
OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "phi3:latest"
TIMEOUT_SECS = 120
RETRY_COUNT = 3
ENCODING = "utf-8"

# Memory settings
SHORT_TERM_LIMIT = 10
CHAT_HISTORY_CONTEXT_LIMIT = 5
DOCUMENT_CONTEXT_WORD_LIMIT = 2000
SUMMARY_TRIGGER_THRESHOLD = 12  # when to trigger summarization

# State settings
STATE_PERSISTENCE_FILE = "conversation_state.json"

# Server settings
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000
DEBUG_MODE = False

# Logging settings
LOG_DIR = os.path.join(PROJECT_ROOT, "logs")
LOG_FILE = os.path.join(LOG_DIR, "assistant.log")
LOG_LEVEL = "INFO"
