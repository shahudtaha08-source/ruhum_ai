"""
assistant.py  —  Ruhum AI
Main assistant logic: builds contextual prompts and returns AI replies.
"""

from brain import Brain
from memory import MemoryManager
from emotion import EmotionDetector


SYSTEM_BASE = """You are Ruhum AI, a personal offline assistant.
You are knowledgeable, warm, and helpful.
You remember user details and personalise every reply.
You keep responses concise unless depth is requested.
Always be respectful, positive, and encouraging."""


class Assistant:
    def __init__(self, brain: Brain, memory: MemoryManager, emotion: EmotionDetector):
        self.brain   = brain
        self.memory  = memory
        self.emotion = emotion

    def respond(self, message: str, context: dict) -> str:
        emotion     = self.emotion.detect(message)
        style_hint  = self.emotion.get_style_hint(emotion)
        user_data   = self.memory.get_long_term()
        history     = self.memory.format_history_for_prompt()

        # ── build system prompt ───────────────────────────────────────────────
        system_parts = [SYSTEM_BASE, f"\nTone guidance: {style_hint}"]

        if user_data.get("name"):
            system_parts.append(f"The user's name is {user_data['name']}.")
        if user_data.get("age"):
            system_parts.append(f"The user is {user_data['age']} years old.")
        if user_data.get("interests"):
            system_parts.append(f"User interests: {', '.join(user_data['interests'])}.")
        if user_data.get("goal"):
            system_parts.append(f"User's current goal: {user_data['goal']}.")

        system_parts.append(
            f"\nCurrent date: {context.get('date', 'unknown')}. "
            f"Current time: {context.get('time', 'unknown')}."
        )

        system_prompt = "\n".join(system_parts)

        # ── build user prompt ─────────────────────────────────────────────────
        prompt_parts = []
        if history:
            prompt_parts.append(f"Conversation so far:\n{history}\n")
        prompt_parts.append(f"User: {message}\nAI:")

        full_prompt = "\n".join(prompt_parts)

        return self.brain.think(full_prompt, system_prompt)
