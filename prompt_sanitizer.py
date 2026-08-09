import re

INTERNAL_PROMPT_MARKERS = [
    "rewriting the scenario",
    "advanced instruction",
    "system prompt",
    "prompt:",
    "tone:",
    "constraints:",
    "example:",
    "assistant behavior",
    "hidden instruction",
    "rewrite template",
    "internal prompt",
    "ai:",
    "assistant:",
    "user:",
    "ai (ruhum ai):",
]

CODE_FENCE_PATTERN = re.compile(r"```.*?```", re.DOTALL | re.IGNORECASE)


def sanitize_user_text(text: str) -> str:
    if not isinstance(text, str):
        return text
    return text.strip()


def sanitize_assistant_text(text: str) -> str:
    if not isinstance(text, str):
        return text

    text = text.strip()
    text = CODE_FENCE_PATTERN.sub("", text)

    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        lowered = stripped.lower()
        if any(lowered.startswith(marker) for marker in INTERNAL_PROMPT_MARKERS):
            break

        if "you are" in lowered and lowered.startswith("you are") and "assistant" in lowered:
            break

        if "hidden" in lowered and "instruction" in lowered:
            break

        if stripped.startswith("---") or stripped.startswith("###") or stripped.startswith("==="):
            break

        lines.append(line)

    cleaned = "\n".join(lines).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def sanitize_text(text: str) -> str:
    if not isinstance(text, str):
        return text
    return sanitize_user_text(text)
