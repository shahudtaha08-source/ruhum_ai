import os
import logging

logger = logging.getLogger('RuhumAI')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# ── default settings ───────────────────────────────────────────────────────
DEFAULTS = {
    "OLLAMA_URL": "http://localhost:11434",
    "MODEL_NAME": "phi3:latest",
    "TIMEOUT_SECS": 120,
    "RETRY_COUNT": 3,
    "ENCODING": "utf-8",
    "SHORT_TERM_LIMIT": 10,
    "CHAT_HISTORY_CONTEXT_LIMIT": 5,
    "DOCUMENT_CONTEXT_WORD_LIMIT": 2000,
    "SUMMARY_TRIGGER_THRESHOLD": 12,
    "STATE_PERSISTENCE_FILE": "conversation_state.json",
    "SERVER_HOST": "0.0.0.0",
    "SERVER_PORT": 5000,
    "DEBUG_MODE": False,
    "LOG_DIR": os.path.join(PROJECT_ROOT, "logs"),
    "LOG_FILE": os.path.join(PROJECT_ROOT, "logs", "assistant.log"),
    "LOG_LEVEL": "INFO"
}

# ── current settings ───────────────────────────────────────────────────────
OLLAMA_URL = DEFAULTS["OLLAMA_URL"]
MODEL_NAME = DEFAULTS["MODEL_NAME"]
TIMEOUT_SECS = DEFAULTS["TIMEOUT_SECS"]
RETRY_COUNT = DEFAULTS["RETRY_COUNT"]
ENCODING = DEFAULTS["ENCODING"]
SHORT_TERM_LIMIT = DEFAULTS["SHORT_TERM_LIMIT"]
CHAT_HISTORY_CONTEXT_LIMIT = DEFAULTS["CHAT_HISTORY_CONTEXT_LIMIT"]
DOCUMENT_CONTEXT_WORD_LIMIT = DEFAULTS["DOCUMENT_CONTEXT_WORD_LIMIT"]
SUMMARY_TRIGGER_THRESHOLD = DEFAULTS["SUMMARY_TRIGGER_THRESHOLD"]
STATE_PERSISTENCE_FILE = DEFAULTS["STATE_PERSISTENCE_FILE"]
SERVER_HOST = DEFAULTS["SERVER_HOST"]
SERVER_PORT = DEFAULTS["SERVER_PORT"]
DEBUG_MODE = DEFAULTS["DEBUG_MODE"]
LOG_DIR = DEFAULTS["LOG_DIR"]
LOG_FILE = DEFAULTS["LOG_FILE"]
LOG_LEVEL = DEFAULTS["LOG_LEVEL"]

# ── validation helpers ─────────────────────────────────────────────────────
def validate_config():
    """Validate current configuration and apply defaults for missing/invalid values."""
    issues = []

    # Check Ollama URL
    if not isinstance(OLLAMA_URL, str) or not OLLAMA_URL.startswith("http"):
        issues.append(f"Invalid OLLAMA_URL: {OLLAMA_URL}, using default")
        globals()["OLLAMA_URL"] = DEFAULTS["OLLAMA_URL"]

    # Check model name
    if not isinstance(MODEL_NAME, str) or not MODEL_NAME:
        issues.append(f"Invalid MODEL_NAME: {MODEL_NAME}, using default")
        globals()["MODEL_NAME"] = DEFAULTS["MODEL_NAME"]

    # Check numeric values
    for key in ["TIMEOUT_SECS", "RETRY_COUNT", "SHORT_TERM_LIMIT", "CHAT_HISTORY_CONTEXT_LIMIT", "DOCUMENT_CONTEXT_WORD_LIMIT", "SUMMARY_TRIGGER_THRESHOLD", "SERVER_PORT"]:
        val = globals()[key]
        if not isinstance(val, int) or val <= 0:
            issues.append(f"Invalid {key}: {val}, using default {DEFAULTS[key]}")
            globals()[key] = DEFAULTS[key]

    # Check directories
    if not os.path.exists(LOG_DIR):
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            logger.info(f"Created log directory: {LOG_DIR}")
        except Exception as e:
            issues.append(f"Failed to create log directory: {e}")

    # Check log level
    valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    if LOG_LEVEL.upper() not in valid_levels:
        issues.append(f"Invalid LOG_LEVEL: {LOG_LEVEL}, using default")
        globals()["LOG_LEVEL"] = DEFAULTS["LOG_LEVEL"]

    if issues:
        logger.warning("Configuration issues found:")
        for issue in issues:
            logger.warning(f"  - {issue}")
    else:
        logger.info("Configuration validation passed")

    return len(issues) == 0

def get_setting(key, default=None):
    """Get a setting value with fallback."""
    return globals().get(key, default or DEFAULTS.get(key))

def ensure_directories():
    """Ensure required directories exist."""
    dirs = [LOG_DIR, os.path.join(PROJECT_ROOT, "memory")]
    for d in dirs:
        try:
            os.makedirs(d, exist_ok=True)
        except Exception as e:
            logger.error(f"Failed to create directory {d}: {e}")

# ── initialization ─────────────────────────────────────────────────────────
ensure_directories()
validate_config()
