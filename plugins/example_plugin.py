"""
example_plugin.py  —  Ruhum AI Plugin
Health & wellness quick-tip assistant.
Copy this file and modify to create your own plugins.
"""

PLUGIN_NAME = "health_assistant"
PLUGIN_DESCRIPTION = "A simple health and wellness quick-tip plugin for RuhumAI."


def run(query: str, brain, memory) -> str:
    prompt = (
        f"As a health and wellness assistant, answer this query briefly and practically:\n"
        f"{query}\n"
        "Provide 3-5 actionable tips. Keep it positive and motivating."
    )
    system = (
        "You are a friendly health coach. "
        "Give safe, general wellness advice. "
        "Always recommend consulting a doctor for medical issues."
    )
    return brain.think(prompt, system)
