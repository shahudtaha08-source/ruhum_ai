import re

BANNED_PATTERNS = [
    r"\bas an ai\b",
    r"\bi am trained on\b",
    r"\bknowledge cutoff\b",
    r"\bi cannot feel\b",
    r"\bi can't feel\b",
    r"\bi do not have feelings\b",
    r"\bi am an ai\b",
    r"\bthis is a simulated\b",
    r"\bmodel\b.*\bnetwork\b",
]

ROMAN_URDU_CUES = [
    "acha", "theek", "nahi", "kya", "yaar", "bhai", "shayad", "abhi", "kuch", "ho sakta", "chalo", "sahi", "dekh", "main", "hmm"
]

GENERIC_AVOID = [
    r"\b(please|kindly)\b",
    r"\b(very|extremely|highly)\b",
    r"\b(literally|basically|actually)\b",
    r"\b(i think|i believe|i feel)\b",
]


def detect_roman_urdu_style(text: str) -> bool:
    if not isinstance(text, str):
        return False
    text_lower = text.lower()
    return any(re.search(rf"\b{re.escape(token)}\b", text_lower) for token in ROMAN_URDU_CUES)


def clean_response(text: str) -> str:
    if not isinstance(text, str):
        return ""

    cleaned = text.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)

    for pattern in BANNED_PATTERNS:
        cleaned = re.sub(pattern, "", cleaned, flags=re.IGNORECASE)

    # Remove overly apologetic or evasive turns-of-phrase.
    cleaned = re.sub(r"\bI (?:can't|cannot|do not|don't|am unable to|am not able to)\b.*?(?:\.|$)", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(?:Sorry|Apologies|Unfortunately)\b.*?(?:\.|$)", "", cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r"\s*[,;:-]+\s*", " ", cleaned)
    cleaned = re.sub(r"\.{2,}", ".", cleaned)
    cleaned = cleaned.strip()
    cleaned = re.sub(r"\s+", " ", cleaned)

    return cleaned


def apply_personality_filter(text: str, prefer_roman_urdu: bool = False) -> str:
    response = clean_response(text)
    if not response:
        return ""

    # Keep the answer short and focused.
    sentences = re.split(r"(?<=[.!?])\s+", response)
    if len(sentences) > 2:
        response = " ".join(sentences[:2]).strip()

    if prefer_roman_urdu and not detect_roman_urdu_style(response):
        # Add a mild Roman Urdu cue without changing meaning.
        if response.endswith("."):
            response = response[:-1] + ". Theek hai."  # preserve concise style
        else:
            response = response + ". Theek hai."

    response = re.sub(r"\s+", " ", response).strip()
    return response


def prefer_roman_urdu_from_memory(memory_data: dict) -> bool:
    if not isinstance(memory_data, dict):
        return False
    style = memory_data.get("language_style", "")
    return style == "roman_urdu"
