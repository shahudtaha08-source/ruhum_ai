import os
from typing import Any
from emotion import EmotionDetector
from memory import MemoryManager
from personality_rules import apply_personality_filter, prefer_roman_urdu_from_memory
from brain import Brain
from logger import logger

SYSTEM_PROMPT_FILE = os.path.join(os.path.dirname(__file__), "system_prompt.txt")


def _load_system_prompt() -> str:
    if os.path.exists(SYSTEM_PROMPT_FILE):
        try:
            with open(SYSTEM_PROMPT_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            pass
    return ""


class ResponsePipeline:
    def __init__(self, brain: Brain, memory: MemoryManager, emotion: EmotionDetector):
        self.brain = brain
        self.memory = memory
        self.emotion = emotion

    def build_prompt(self, message: str, context: dict, current_state: str = "normal", style_hint: str = "") -> tuple[str, str]:
        """Build a prompt and system prompt for the local model."""
        emotion = self.emotion.detect(message)
        user_data = self.memory.get_long_term()
        history = self.memory.format_history_for_prompt()

        system_prompt_text = _load_system_prompt()
        if system_prompt_text:
            system_parts = [system_prompt_text]
        else:
            system_parts = [
                "You are Ruhum AI, a calm and grounded offline assistant.",
                "Keep responses concise unless the user explicitly asks for detail.",
                "Avoid corporate language, generic motivational wording, and self-referential model statements.",
                "Respond in a natural, emotionally aware way that feels direct and honest.",
            ]

        if current_state and current_state != "normal":
            system_parts.append(self._state_guidance(current_state))

        if style_hint and "neutral" not in style_hint.lower():
            system_parts.append(style_hint)

        if style_hint and "neutral" not in style_hint.lower():
            system_parts.append(style_hint)

        if user_data:
            facts = []
            if user_data.get("name"):
                facts.append(f"Name: {user_data['name']}")
            if user_data.get("location"):
                facts.append(f"Location: {user_data['location']}")
            if user_data.get("goals"):
                goals = ', '.join(user_data['goals']) if isinstance(user_data.get("goals"), list) else user_data['goals']
                facts.append(f"Goals: {goals}")
            if user_data.get("preferences"):
                prefs = ', '.join(user_data['preferences']) if isinstance(user_data.get("preferences"), list) else user_data['preferences']
                facts.append(f"Preferences: {prefs}")
            if facts:
                system_parts.append("Remember these user details when relevant: " + "; ".join(facts))

        system_parts.append(
            f"Current local date: {context.get('date', 'unknown')}. "
            f"Current local time: {context.get('time', 'unknown')}.")

        if history:
            system_parts.append("Use recent conversation context sparingly to maintain coherence.")

        prompt_parts = []
        if history:
            prompt_parts.append(f"Recent context:\n{history}\n")
        prompt_parts.append(f"User: {message}\nAssistant:")

        return "\n".join(prompt_parts), "\n".join(system_parts)

    def generate_response(self, message: str, context: dict, current_state: str = "normal", style_hint: str = "") -> str:
        """Run the complete response generation pipeline."""
        prompt, system_prompt = self.build_prompt(message, context, current_state=current_state, style_hint=style_hint)
        raw_response = self.brain.think(prompt, system_prompt)

        memory_data = self.memory.get_long_term()
        prefer_roman = prefer_roman_urdu_from_memory(memory_data)
        final_text = apply_personality_filter(raw_response, prefer_roman)

        if not final_text:
            return "Sorry, I couldn't form a good answer just now."

        logger.debug(
            "Response pipeline raw=%s final=%s",
            raw_response[:120], final_text[:120]
        )
        return final_text
