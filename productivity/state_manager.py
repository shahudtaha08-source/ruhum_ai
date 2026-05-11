"""
state_manager.py — RuhumAI Productivity Module
Lightweight state management for productivity modes.
Preserves routing simplicity while adapting assistant behavior.
"""

import os
import json
from datetime import datetime
from typing import Optional, Dict, List

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_FILE = os.path.join(BASE_DIR, "memory", "productivity_state.json")


def _load_state() -> Dict:
    """Load productivity state."""
    if not os.path.exists(STATE_FILE):
        return {
            "current_mode": "normal",
            "focus_mode_active": False,
            "workspace": None,
            "session_start": None,
            "mode_history": []
        }
    
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {
            "current_mode": "normal",
            "focus_mode_active": False,
            "workspace": None,
            "session_start": None,
            "mode_history": []
        }


def _save_state(state: Dict):
    """Save productivity state."""
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    temp_path = STATE_FILE + ".tmp"
    
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(temp_path, STATE_FILE)
    except Exception as e:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass
        raise


class StateManager:
    """Manage productivity modes and session state."""
    
    # Productivity modes with adaptive prompts
    MODES = {
        "normal": {
            "description": "Standard assistant mode",
            "prompt_hint": "Be helpful and conversational",
            "features": ["chat", "tasks", "reminders"]
        },
        "coding": {
            "description": "Developer focus mode",
            "prompt_hint": "Focus on code, debugging, and technical problems. Be concise and direct.",
            "features": ["chat", "tasks", "reminders"],
            "workspace": "coding"
        },
        "study": {
            "description": "Learning and education mode",
            "prompt_hint": "Help explain concepts, provide learning resources, encourage understanding.",
            "features": ["chat", "tasks", "reminders"],
            "workspace": "study"
        },
        "productivity": {
            "description": "Task and productivity focus",
            "prompt_hint": "Help organize tasks, prioritize work, and track progress.",
            "features": ["chat", "tasks", "reminders"],
            "workspace": "productivity"
        },
        "focus": {
            "description": "Deep focus mode (minimal interruptions)",
            "prompt_hint": "Be concise, minimal responses. User is in deep focus.",
            "features": ["tasks", "reminders"],  # No chat
            "interruption_level": "low"
        }
    }
    
    def set_mode(self, mode: str) -> Dict:
        """
        Set productivity mode.
        
        Args:
            mode: One of MODES keys
        
        Returns:
            New mode info
        """
        if mode not in self.MODES:
            return {"error": f"Invalid mode. Available: {list(self.MODES.keys())}"}
        
        state = _load_state()
        
        # Add to history
        if not state.get("mode_history"):
            state["mode_history"] = []
        
        state["mode_history"].append({
            "mode": mode,
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": self._calculate_duration(state)
        })
        
        # Update current mode
        state["current_mode"] = mode
        state["session_start"] = datetime.now().isoformat()
        
        # Set workspace if defined
        if "workspace" in self.MODES[mode]:
            state["workspace"] = self.MODES[mode]["workspace"]
        
        _save_state(state)
        
        return {
            "mode": mode,
            "description": self.MODES[mode]["description"],
            "features": self.MODES[mode]["features"],
            "prompt_hint": self.MODES[mode]["prompt_hint"]
        }
    
    def get_current_mode(self) -> Dict:
        """Get current mode and its details."""
        state = _load_state()
        mode = state.get("current_mode", "normal")
        
        if mode not in self.MODES:
            mode = "normal"
        
        mode_info = self.MODES[mode].copy()
        mode_info["mode"] = mode
        mode_info["active_workspace"] = state.get("workspace")
        mode_info["session_duration_seconds"] = self._calculate_duration(state)
        
        return mode_info
    
    def enable_focus_mode(self, duration_minutes: int = 60) -> Dict:
        """
        Enable deep focus mode.
        
        Args:
            duration_minutes: How long focus mode should last
        
        Returns:
            Focus mode info
        """
        state = _load_state()
        state["focus_mode_active"] = True
        state["focus_mode_until"] = datetime.now().isoformat()  # TODO: add duration logic
        _save_state(state)
        
        return {
            "focus_mode": "enabled",
            "duration_minutes": duration_minutes,
            "interruption_level": "low",
            "message": "Deep focus enabled. Minimize notifications and distractions."
        }
    
    def disable_focus_mode(self) -> Dict:
        """Disable focus mode."""
        state = _load_state()
        state["focus_mode_active"] = False
        _save_state(state)
        
        return {"focus_mode": "disabled"}
    
    def is_focus_mode_active(self) -> bool:
        """Check if focus mode is active."""
        state = _load_state()
        return state.get("focus_mode_active", False)
    
    def get_prompt_context(self) -> Dict:
        """
        Get context for system prompt based on current mode.
        Used by intent router to adapt assistant behavior.
        """
        mode_info = self.get_current_mode()
        
        return {
            "mode": mode_info["mode"],
            "system_hint": mode_info.get("prompt_hint", ""),
            "active_features": mode_info.get("features", []),
            "focus_mode_active": self.is_focus_mode_active(),
            "workspace": mode_info.get("active_workspace"),
            "interruption_level": mode_info.get("interruption_level", "normal")
        }
    
    def get_session_stats(self) -> Dict:
        """Get current session statistics."""
        state = _load_state()
        history = state.get("mode_history", [])
        
        total_time = self._calculate_duration(state)
        
        mode_counts = {}
        for entry in history:
            mode = entry.get("mode")
            mode_counts[mode] = mode_counts.get(mode, 0) + 1
        
        return {
            "current_mode": state.get("current_mode"),
            "session_duration_seconds": total_time,
            "focus_mode_active": state.get("focus_mode_active", False),
            "workspace": state.get("workspace"),
            "modes_used": mode_counts,
            "total_mode_switches": len(history)
        }
    
    def _calculate_duration(self, state: Dict) -> int:
        """Calculate duration of current session in seconds."""
        session_start = state.get("session_start")
        if not session_start:
            return 0
        
        try:
            start_time = datetime.fromisoformat(session_start)
            return int((datetime.now() - start_time).total_seconds())
        except Exception:
            return 0
    
    def reset_session(self) -> Dict:
        """Reset session state."""
        new_state = {
            "current_mode": "normal",
            "focus_mode_active": False,
            "workspace": None,
            "session_start": datetime.now().isoformat(),
            "mode_history": []
        }
        _save_state(new_state)
        
        return {"session": "reset", "mode": "normal"}


# Module-level singleton
_state_manager = None

def get_state_manager() -> StateManager:
    """Get or create state manager singleton."""
    global _state_manager
    if _state_manager is None:
        _state_manager = StateManager()
    return _state_manager
