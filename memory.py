"""
memory.py  —  Ruhum AI
Short-term (last 10 chats) + Long-term (user facts) memory stored in local JSON.
"""

import os, json, re
from datetime import datetime

BASE_DIR    = os.path.dirname(os.path.abspath(__file__))
MEMORY_DIR  = os.path.join(BASE_DIR, "memory")

CHAT_FILE   = os.path.join(MEMORY_DIR, "chat_memory.json")
ASST_FILE   = os.path.join(MEMORY_DIR, "assistant_memory.json")
KNOW_FILE   = os.path.join(MEMORY_DIR, "knowledge_memory.json")

SHORT_TERM_LIMIT = 10


def _load(path: str) -> dict | list:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {} if path != CHAT_FILE else []


def _save(path: str, data):
    os.makedirs(MEMORY_DIR, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class MemoryManager:
    # ── short-term ────────────────────────────────────────────────────────────
    def save_conversation(self, user_msg: str, ai_reply: str):
        history = _load(CHAT_FILE)
        history.append({
            "timestamp": datetime.now().isoformat(),
            "user":  user_msg,
            "ai":    ai_reply,
        })
        history = history[-SHORT_TERM_LIMIT:]   # keep only last 10
        _save(CHAT_FILE, history)

    def get_recent_conversations(self) -> list:
        return _load(CHAT_FILE)

    def clear_short_term(self):
        _save(CHAT_FILE, [])

    def format_history_for_prompt(self) -> str:
        history = self.get_recent_conversations()
        if not history:
            return ""
        lines = []
        for h in history[-5:]:          # use last 5 for context
            lines.append(f"User: {h['user']}")
            lines.append(f"AI:   {h['ai']}")
        return "\n".join(lines)

    # ── long-term ─────────────────────────────────────────────────────────────
    def get_long_term(self) -> dict:
        return _load(ASST_FILE) or {}

    def set_long_term(self, key: str, value):
        data = self.get_long_term()
        data[key] = value
        _save(ASST_FILE, data)

    def extract_and_learn(self, message: str):
        """Automatically extract user facts from natural speech."""
        msg = message.strip()

        # name
        m = re.search(r"my name is ([A-Za-z]+)", msg, re.IGNORECASE)
        if m:
            self.set_long_term("name", m.group(1))

        # age
        m = re.search(r"i(?:'m| am) (\d{1,3}) years? old", msg, re.IGNORECASE)
        if m:
            self.set_long_term("age", int(m.group(1)))

        # interests
        m = re.search(r"i (?:like|love|enjoy) (.+?)(?:\.|$)", msg, re.IGNORECASE)
        if m:
            interest = m.group(1).strip().rstrip(".")
            data = self.get_long_term()
            interests = data.get("interests", [])
            if interest not in interests:
                interests.append(interest)
            self.set_long_term("interests", interests)

        # goals
        m = re.search(r"my goal is (.+?)(?:\.|$)", msg, re.IGNORECASE)
        if m:
            self.set_long_term("goal", m.group(1).strip())

    # ── knowledge base ────────────────────────────────────────────────────────
    def get_knowledge(self) -> dict:
        return _load(KNOW_FILE) or {}

    def save_knowledge(self, key: str, value: str):
        data = self.get_knowledge()
        data[key] = {"content": value, "saved_at": datetime.now().isoformat()}
        _save(KNOW_FILE, data)
