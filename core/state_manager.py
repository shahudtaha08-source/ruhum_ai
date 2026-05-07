"""
core/state_manager.py – Lightweight conversation state tracking for RuhumAI.

Tracks the current conversational context to improve routing and prompt adaptation.
States are simple strings with no complex state machines.
"""

from logger import logger
from config.settings import STATE_PERSISTENCE_FILE
import os
import json
from datetime import datetime

class StateManager:
    """Manages lightweight conversational states.

    States:
    - normal: General conversation
    - study: Study assistance mode
    - productivity: Task/productivity focus
    - qa: Focused question-answering mode
    """

    VALID_STATES = {"normal", "study", "productivity", "qa"}

    def __init__(self):
        self.current_state = "normal"
        self.state_file = os.path.join(os.path.dirname(__file__), "..", "memory", STATE_PERSISTENCE_FILE)
        self._load_state()

    def _load_state(self):
        """Load persisted state if available."""
        try:
            if os.path.exists(self.state_file):
                with open(self.state_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if data.get("state") in self.VALID_STATES:
                        self.current_state = data["state"]
        except Exception:
            # If loading fails, keep default
            pass

    def _save_state(self):
        """Persist current state."""
        try:
            os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
            data = {
                "state": self.current_state,
                "updated_at": datetime.now().isoformat()
            }
            with open(self.state_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            # Don't fail if saving doesn't work
            pass

    def set_state(self, new_state: str) -> bool:
        """Set the current conversational state.

        Returns True if state was changed, False if invalid or same.
        """
        if new_state not in self.VALID_STATES:
            logger.warning("Invalid state requested: %s", new_state)
            return False

        if new_state == self.current_state:
            return False

        old_state = self.current_state
        self.current_state = new_state
        self._save_state()
        logger.info("State changed: %s -> %s", old_state, new_state)
        return True

    def get_state(self) -> str:
        """Get the current state."""
        return self.current_state

    def infer_state_from_message(self, message: str) -> str:
        """Lightweight state inference from message content.

        Returns suggested state based on keywords, or current state if no clear match.
        """
        lowered = message.lower()

        # Study-related keywords
        study_keywords = {"study", "learn", "exam", "test", "homework", "lesson", "course", "subject"}
        if any(kw in lowered for kw in study_keywords):
            return "study"

        # Productivity/task keywords
        productivity_keywords = {"task", "todo", "schedule", "plan", "work", "productivity", "goal", "deadline"}
        if any(kw in lowered for kw in productivity_keywords):
            return "productivity"

        # Q&A keywords
        qa_keywords = {"what", "how", "why", "when", "where", "explain", "tell me", "question"}
        question_count = sum(1 for kw in qa_keywords if kw in lowered)
        if question_count >= 2:  # Multiple questions suggest Q&A mode
            return "qa"

        return self.current_state  # No clear inference, keep current