"""
memory.py  —  Ruhum AI
Short-term (last 10 chats) + Long-term (user facts) memory stored in local JSON.
"""

import os, json, re
from datetime import datetime
from config.settings import SHORT_TERM_LIMIT, SUMMARY_TRIGGER_THRESHOLD
from emotion import EmotionDetector
from memory_summary import is_roman_urdu
from prompt_sanitizer import sanitize_user_text, sanitize_assistant_text


def _load_json_safe(path: str, default=None) -> dict | list:
    """Safely load JSON with corruption recovery."""
    if default is None:
        default = {} if "chat_memory" not in path else []

    if not os.path.exists(path):
        return default

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data
    except (json.JSONDecodeError, IOError, UnicodeDecodeError) as e:
        print(f"Warning: Corrupted memory file {path}, resetting to default: {e}")
        # Backup corrupted file
        backup_path = path + ".backup"
        try:
            if os.path.exists(path):
                os.rename(path, backup_path)
        except Exception:
            pass  # Ignore backup failure
        return default

def _save_json_safe(path: str, data):
    """Safely save JSON with atomic writes."""
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Write to temporary file first
    temp_path = path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        # Atomic move
        os.replace(temp_path, path)
    except Exception as e:
        print(f"Error saving {path}: {e}")
        # Clean up temp file
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception:
            pass
        raise


def _save(path: str, data):
    return _save_json_safe(path, data)


def _load(path: str, default=None):
    return _load_json_safe(path, default)


def _sanitize_text(text: str) -> str:
    """Basic text sanitization for user and assistant text storage."""
    if not isinstance(text, str):
        return text
    return sanitize_user_text(text)


def _sanitize_assistant_text(text: str) -> str:
    """Sanitize assistant output to remove prompt leakage and hidden fragments."""
    if not isinstance(text, str):
        return text
    return sanitize_assistant_text(text)


def _extract_explicit_preference(message: str) -> str | None:
    clean = message.strip()
    m = re.search(
        r"\b(?:my favorite(?: (?:movie|food|book|hobby|sport|thing))? is|i (?:like|love|enjoy|prefer))\s+(.+?)(?:[.?!]|$)",
        clean,
        re.IGNORECASE,
    )
    if not m:
        return None

    pref = m.group(1).strip().rstrip(".")
    if len(pref) > 60:
        return None
    if re.search(r"\b(that|when|because|if|should|could|would|may|might)\b", pref, re.IGNORECASE):
        return None
    if re.search(r"\b(you|this|that|these|those)\b", pref, re.IGNORECASE):
        return None

    return pref


def _extract_explicit_goal(message: str) -> str | None:
    clean = message.strip()
    m = re.search(r"\bmy goal is\s+(.+?)(?:[.?!]|$)", clean, re.IGNORECASE)
    if not m:
        return None
    goal = m.group(1).strip().rstrip(".")
    return goal if len(goal) <= 100 else None


def _extract_explicit_identity(message: str) -> dict:
    clean = message.strip()
    facts = {}

    m = re.search(r"\bmy name is\s+([A-Za-z]+)\b", clean, re.IGNORECASE)
    if m:
        facts["name"] = m.group(1).strip()

    m = re.search(r"\bi(?:'m| am) (\d{1,3}) years? old\b", clean, re.IGNORECASE)
    if m:
        facts["age"] = int(m.group(1))

    m = re.search(r"\bi work as\s+([A-Za-z0-9 ,'-]+?)(?:[.?!]|$)", clean, re.IGNORECASE)
    if m:
        facts["occupation"] = m.group(1).strip()

    m = re.search(r"\bi live in\s+([A-Za-z0-9 ,'-]+?)(?:[.?!]|$)", clean, re.IGNORECASE)
    if m:
        facts["location"] = m.group(1).strip()

    return facts


class MemoryManager:
    # ── short-term ────────────────────────────────────────────────────────────
    def save_conversation(self, user_msg: str, ai_reply: str):
        history = _load_json_safe(CHAT_FILE, [])
        user_msg = _sanitize_text(user_msg)
        ai_reply = _sanitize_assistant_text(ai_reply)

        history.append({
            "timestamp": datetime.now().isoformat(),
            "user":  user_msg,
            "ai":    ai_reply,
        })
        history = history[-SHORT_TERM_LIMIT:]   # keep only last 10
        _save_json_safe(CHAT_FILE, history)

        # Classify and store categorized memories
        classification = self.classify_memory(user_msg, ai_reply)
        if classification:
            self._store_classified_memories(classification)

    def get_recent_conversations(self) -> list:
        return _load_json_safe(CHAT_FILE, [])

    def clear_short_term(self):
        _save_json_safe(CHAT_FILE, [])

    def format_history_for_prompt(self) -> str:
        """Smart history formatting with summarization for scalability."""
        history = self.get_recent_conversations()
        if not history:
            return ""

        # If history is small, use recent messages directly
        if len(history) <= 5:
            lines = []
            for h in history:
                user_text = _sanitize_text(h.get('user', ''))
                ai_text = _sanitize_text(h.get('ai', ''))
                lines.append(f"User: {user_text}")
                lines.append(f"AI:   {ai_text}")
            return "\n".join(lines)

        # For larger history, use summaries + recent messages
        summaries = self.get_summaries()
        recent_count = 3  # keep last 3 messages fresh
        summary_text = ""

        if summaries:
            # Use the most recent summary
            latest_summary = summaries[-1]
            summary_text = f"Previous conversation summary: {latest_summary['summary']}\n\n"

        # Add recent messages
        recent = history[-recent_count:]
        lines = [summary_text] if summary_text else []
        for h in recent:
            user_text = _sanitize_text(h.get('user', ''))
            ai_text = sanitize_assistant_text(h.get('ai', ''))
            lines.append(f"User: {user_text}")
            lines.append(f"AI:   {ai_text}")

        return "\n".join(lines)

    # ── long-term ─────────────────────────────────────────────────────────────
    def get_long_term(self) -> dict:
        return _load_json_safe(ASST_FILE, {})

    def set_long_term(self, key: str, value):
        data = self.get_long_term()
        data[key] = value
        _save(ASST_FILE, data)

    def extract_and_learn(self, message: str):
        """Automatically extract user facts from natural speech."""
        msg = message.strip()
        data = self.get_long_term()

        # Explicit identity facts only
        facts = _extract_explicit_identity(msg)
        for key, value in facts.items():
            if value and not data.get(key):
                self.set_long_term(key, value)
                data[key] = value

        # Language style preference
        msg_lower = msg.lower()
        if "roman urdu" in msg_lower or "roman-urdu" in msg_lower or is_roman_urdu(msg):
            if data.get("language_style") != "roman_urdu":
                self.set_long_term("language_style", "roman_urdu")
                data["language_style"] = "roman_urdu"

        # Explicit stable preferences / interests
        preference = _extract_explicit_preference(msg)
        if preference:
            preferences = data.get("preferences", [])
            if preference not in preferences:
                preferences.append(preference)
                self.set_long_term("preferences", preferences)
                data["preferences"] = preferences

        # Explicit goals only
        goal = _extract_explicit_goal(msg)
        if goal:
            goals = data.get("goals", [])
            if goal not in goals:
                goals.append(goal)
                self.set_long_term("goals", goals)
                data["goals"] = goals

        # Emotional memory: note if the user expresses non-neutral tone
        emotion_detector = EmotionDetector()
        emotion_label = emotion_detector.detect(msg)
        if emotion_label != "neutral":
            if data.get("emotional_state") != emotion_label:
                self.set_long_term("emotional_state", emotion_label)
                data["emotional_state"] = emotion_label

    def classify_memory(self, message: str, ai_response: str) -> dict:
        """Classify conversation content into memory categories.

        Returns a dict with categories and their content.
        Categories: identity, preferences, tasks, knowledge
        """
        classification = {
            "identity": [],
            "preferences": [],
            "tasks": [],
            "knowledge": []
        }

        msg_lower = message.lower()

        # Identity: only explicit self-identification patterns
        identity_patterns = [
            r"\bmy name is\b",
            r"\bi work as\b",
            r"\bi live in\b",
            r"\bi was born\b",
            r"\bi am \d{1,3} years? old\b"
        ]
        if any(re.search(p, msg_lower) for p in identity_patterns):
            classification["identity"].append(message)

        # Preferences: explicit statements only
        preference = _extract_explicit_preference(message)
        if preference:
            classification["preferences"].append(preference)

        # Tasks: explicit task and scheduling requests
        task_keywords = ["remind me", "schedule", "todo", "task", "plan", "deadline", "meeting"]
        if any(kw in msg_lower for kw in task_keywords):
            classification["tasks"].append(message)

        # Knowledge: explicit questions and factual queries
        knowledge_indicators = ["what is", "how does", "explain", "tell me about", "fact"]
        if any(kw in msg_lower for kw in knowledge_indicators):
            classification["knowledge"].append(f"Q: {message}\nA: {ai_response}")

        return {k: v for k, v in classification.items() if v}  # Remove empty categories

    def _store_classified_memories(self, classification: dict):
        """Store classified memories in appropriate files."""
        for category, items in classification.items():
            if category == "identity":
                # Store in assistant memory
                data = self.get_long_term()
                for item in items:
                    # Extract key facts and store them
                    if "name" in item.lower():
                        m = re.search(r"my name is ([A-Za-z]+)", item, re.IGNORECASE)
                        if m and not data.get("name"):
                            data["name"] = m.group(1)
                    elif "age" in item.lower():
                        m = re.search(r"i(?:'m| am) (\d{1,3}) years? old", item, re.IGNORECASE)
                        if m and not data.get("age"):
                            data["age"] = int(m.group(1))
                if data != self.get_long_term():
                    _save(ASST_FILE, data)

            elif category == "preferences":
                # Store explicit preference phrases in assistant memory
                data = self.get_long_term()
                preferences = data.get("preferences", [])
                for item in items:
                    if item not in preferences:
                        preferences.append(item)
                if preferences:
                    data["preferences"] = preferences
                    _save(ASST_FILE, data)

            elif category == "tasks":
                # Store tasks in a separate tasks file
                tasks_data = _load_json_safe(TASKS_FILE, [])
                for item in items:
                    task_entry = {
                        "content": item,
                        "timestamp": datetime.now().isoformat(),
                        "completed": False
                    }
                    tasks_data.append(task_entry)
                _save(TASKS_FILE, tasks_data)

            elif category == "knowledge":
                # Store knowledge in knowledge file
                knowledge_data = self.get_knowledge()
                for item in items:
                    # Use a simple hash of the question as key
                    key = f"qa_{hash(item) % 10000}"
                    if key not in knowledge_data:
                        knowledge_data[key] = {
                            "content": item,
                            "saved_at": datetime.now().isoformat()
                        }
                _save(KNOW_FILE, knowledge_data)

    # ── knowledge base ────────────────────────────────────────────────────────
    def get_knowledge(self) -> dict:
        return _load_json_safe(KNOW_FILE, {})

    def save_knowledge(self, key: str, value: str):
        data = self.get_knowledge()
        data[key] = {"content": value, "saved_at": datetime.now().isoformat()}
        _save(KNOW_FILE, data)

    # ── conversation summarization ────────────────────────────────────────────
    def get_summaries(self) -> list:
        data = _load_json_safe(SUMMARIES_FILE, {"conversation_summaries": []})
        return data.get("conversation_summaries", [])

    def add_summary(self, summary_text: str, period: str):
        data = _load_json_safe(SUMMARIES_FILE, {"conversation_summaries": []})
        summary_id = f"summary_{len(data['conversation_summaries']) + 1:03d}"
        summary_entry = {
            "id": summary_id,
            "period": period,
            "summary": summary_text,
            "created_at": datetime.now().isoformat()
        }
        data["conversation_summaries"].append(summary_entry)
        data["last_summarized_index"] = len(self.get_recent_conversations()) - 1
        _save_json_safe(SUMMARIES_FILE, data)

    def should_summarize(self) -> bool:
        """Check if we should create a summary (when history exceeds threshold)."""
        history = self.get_recent_conversations()
        return len(history) > SUMMARY_TRIGGER_THRESHOLD

    def summarize_old_conversations(self, brain):
        """Create a lightweight summary of older conversations using the model."""
        if not self.should_summarize():
            return

        history = self.get_recent_conversations()
        data = _load(SUMMARIES_FILE) or {"conversation_summaries": []}
        last_summarized = data.get("last_summarized_index", 0)

        # Summarize conversations from last_summarized to current - 5
        to_summarize = history[last_summarized:len(history)-5]
        if not to_summarize:
            return

        # Build summary prompt
        conversation_text = "\n".join([
            f"User: {_sanitize_text(h.get('user', ''))}\nAI: {_sanitize_text(h.get('ai', ''))}"
            for h in to_summarize
        ])

        summary_prompt = (
            "Summarize the following conversation in 2-3 sentences, "
            "focusing on key topics, user preferences, and important context. "
            "Keep it concise and useful for future conversations.\n\n"
            f"Conversation:\n{conversation_text}\n\nSummary:"
        )

        system_prompt = (
            "You are a conversation summarizer. Create brief, accurate summaries "
            "that capture the essence of user interactions."
        )

        try:
            summary = brain.think(summary_prompt, system_prompt)
            # Clean up summary (remove extra whitespace)
            summary = " ".join(summary.split())

            # Determine period
            if to_summarize:
                start_date = to_summarize[0]['timestamp'][:10]
                end_date = to_summarize[-1]['timestamp'][:10]
                period = f"{start_date} to {end_date}" if start_date != end_date else start_date
            else:
                period = "unknown"

            self.add_summary(summary, period)
        except Exception:
            # If summarization fails, skip it to avoid breaking the system
            pass

# ── file paths ───────────────────────────────────────────────────────────────
MEMORY_DIR = os.path.join(os.path.dirname(__file__), "memory")
CHAT_FILE = os.path.join(MEMORY_DIR, "chat_memory.json")
ASST_FILE = os.path.join(MEMORY_DIR, "assistant_memory.json")
KNOW_FILE = os.path.join(MEMORY_DIR, "knowledge_memory.json")
TASKS_FILE = os.path.join(MEMORY_DIR, "tasks.json")
SUMMARIES_FILE = os.path.join(MEMORY_DIR, "summaries.json")
