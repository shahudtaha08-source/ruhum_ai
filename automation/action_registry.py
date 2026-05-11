import os
import logging

logger = logging.getLogger('RuhumAI')
HOME_DIR = os.path.expanduser("~")

# Approved paths are intentionally limited to safe user folders.
APPROVED_PATHS = [
    os.path.join(HOME_DIR, "Documents"),
    os.path.join(HOME_DIR, "Desktop"),
    os.path.join(HOME_DIR, "OneDrive"),
    os.path.join(HOME_DIR, "OneDrive", "Code"),
    os.path.join(HOME_DIR, "OneDrive", "Notes"),
    os.path.join(HOME_DIR, "Documents", "Projects"),
    os.path.join(HOME_DIR, "Documents", "Learning")
]

# Centralized registry of approved actions
ACTION_REGISTRY = {
    "open_notepad": {
        "description": "Open Windows Notepad",
        "callable": lambda: os.startfile("notepad.exe"),
        "requires_confirmation": False,
        "timeout": 5
    },
    "open_calculator": {
        "description": "Open Windows Calculator",
        "callable": lambda: os.startfile("calc.exe"),
        "requires_confirmation": False,
        "timeout": 5
    },
    "open_browser": {
        "description": "Open default web browser or a safe URL",
        "callable": lambda url="https://www.google.com": os.startfile(url),
        "requires_confirmation": False,
        "timeout": 10
    },
    "open_vscode": {
        "description": "Open Visual Studio Code",
        "callable": lambda: os.startfile("code"),  # Assuming code is in PATH
        "requires_confirmation": False,
        "timeout": 10
    },
    "open_folder": {
        "description": "Open approved folder in Explorer",
        "callable": lambda path: os.startfile(path),
        "requires_confirmation": True,
        "timeout": 5,
        "approved_paths": APPROVED_PATHS
    }
}

def get_action(action_name):
    """Retrieve action metadata from registry."""
    return ACTION_REGISTRY.get(action_name)

def list_actions():
    """List all approved actions."""
    return list(ACTION_REGISTRY.keys())