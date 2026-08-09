import re
from datetime import datetime
from prompt_sanitizer import sanitize_user_text, sanitize_assistant_text

ROMAN_URDU_KEYWORDS = [
    "acha", "theek", "nahi", "kya", "yaar", "bhai", "shayad", "abhi", "kuch", "ho sakta", "chalo", "sahi", "dekh"
]

PREFERENCE_HINTS = [
    r"\bI prefer\b",
    r"\bI like\b",
    r"\bI want\b",
    r"\bPlease keep it\b",
    r"\bdirect answer\b",
    r"\bshort answer\b",
    r"\bmore casual\b",
    r"\bmore simple\b",
]


def is_roman_urdu(text: str) -> bool:
    if not isinstance(text, str):
        return False
    lower = text.lower()
    return any(re.search(rf"\b{re.escape(token)}\b", lower) for token in ROMAN_URDU_KEYWORDS)


def build_summary_prompt(history: list[dict]) -> tuple[str, str, str]:
    conversation_text = "\n".join(
        f"User: {sanitize_user_text(item.get('user', ''))}\nAI: {sanitize_assistant_text(item.get('ai', ''))}"
        for item in history
    )
    system_prompt = (
        "You are a conversation summarizer. Create short, accurate summaries that capture the key topics, user preferences, emotional tone, and any recurring goals. "
        "Avoid filler language."
    )
    user_prompt = (
        "Summarize the following conversation in 2-3 brief sentences. "
        "Focus on important facts, user preferences, emotional patterns, and goals.\n\n"
        f"Conversation:\n{conversation_text}\n\nSummary:"
    )
    return user_prompt, system_prompt, "summary"


def extract_emotional_state(history: list[dict]) -> str | None:
    if not history:
        return None
    emotions = {
        "stressed": 0,
        "sad": 0,
        "angry": 0,
        "confused": 0,
        "happy": 0,
        "neutral": 0,
    }
    for item in history:
        text = sanitize_user_text(item.get('user', ''))
        if not text:
            continue
        lower = text.lower()
        for emotion in emotions:
            if emotion == "neutral":
                continue
            if emotion in lower:
                emotions[emotion] += 1
    dominant = max(emotions, key=emotions.get)
    return dominant if emotions.get(dominant, 0) > 0 else None


def clean_memory_value(value: str) -> str:
    return value.strip() if isinstance(value, str) else value


def format_goal_list(goals: list[str]) -> str:
    return ", ".join(str(g).strip() for g in goals if g)
