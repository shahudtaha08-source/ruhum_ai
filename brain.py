"""
brain.py  —  Ruhum AI
Handles all communication with the local model provider.
"""

from core.model_provider import ModelProvider


class Brain:
    def __init__(self):
        self.provider = ModelProvider()

    def think(self, prompt: str, system_prompt: str = "") -> str:
        """Send a prompt to the local model provider and return the response text."""
        try:
            return self.provider.generate(prompt, system_prompt)
        except Exception as exc:
            message = str(exc)
            if "ConnectionError" in type(exc).__name__:
                return (
                    "⚠️ Ollama is not running. Please start Ollama and make sure "
                    "the model is available and the service is reachable."
                )
            if "Timeout" in type(exc).__name__:
                return "⚠️ The model took too long to respond. Please try again."
            return f"⚠️ Brain error: {message}"

    def is_alive(self) -> bool:
        """Quick health check — returns True if the local model provider is reachable."""
        return self.provider.is_alive()
