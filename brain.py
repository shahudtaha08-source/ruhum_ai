"""
brain.py  —  Ruhum AI
Handles all communication with Ollama / Llama3 running locally.
"""

import requests
import json

OLLAMA_URL   = "http://localhost:11434/api/generate"
MODEL_NAME   = "llama3"
TIMEOUT_SECS = 120


class Brain:
    def __init__(self):
        self.model = MODEL_NAME

    def think(self, prompt: str, system_prompt: str = "") -> str:
        """Send a prompt to Ollama and return the response text."""
        payload = {
            "model":  self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            payload["system"] = system_prompt

        try:
            resp = requests.post(OLLAMA_URL, json=payload, timeout=TIMEOUT_SECS)
            resp.raise_for_status()
            data = resp.json()
            return data.get("response", "").strip()

        except requests.exceptions.ConnectionError:
            return (
                "⚠️ Ollama is not running. Please start Ollama and make sure "
                "the llama3 model is pulled (`ollama pull llama3`)."
            )
        except requests.exceptions.Timeout:
            return "⚠️ The model took too long to respond. Please try again."
        except Exception as e:
            return f"⚠️ Brain error: {str(e)}"

    def is_alive(self) -> bool:
        """Quick health check — returns True if Ollama is reachable."""
        try:
            requests.get("http://localhost:11434", timeout=3)
            return True
        except Exception:
            return False
