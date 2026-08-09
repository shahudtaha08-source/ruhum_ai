import requests
import json
import time
from config.settings import OLLAMA_URL, MODEL_NAME, TIMEOUT_SECS, RETRY_COUNT, ENCODING
from logger import logger
from prompt_sanitizer import sanitize_assistant_text

class ModelProvider:
    """Centralised wrapper for local LLM calls.

    Currently uses Ollama's /api/generate endpoint but isolates the
    request logic so other models (Gemma, Qwen, etc.) can be swapped in later.
    """

    def __init__(self):
        self.base_url = OLLAMA_URL.rstrip("/")
        self.endpoint = f"{self.base_url}/api/generate"
        self.model = MODEL_NAME
        self.timeout = TIMEOUT_SECS
        self.retries = RETRY_COUNT

    def is_alive(self) -> bool:
        try:
            health_url = self.base_url
            response = requests.get(health_url, timeout=3)
            return response.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        """Send *prompt* (and optional *system_prompt*) to the LLM.

        Returns the raw response text. Raises ``Exception`` on unrecoverable
        errors – callers should handle it and present a friendly message.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            payload["system"] = system_prompt

        for attempt in range(1, self.retries + 1):
            try:
                resp = requests.post(self.endpoint, json=payload, timeout=self.timeout)
                resp.raise_for_status()
                data = resp.json()
                # Ensure proper UTF‑8 handling
                response = data.get("response", "").strip()
                response = response.encode(ENCODING, errors="ignore").decode(ENCODING)
                return sanitize_assistant_text(response)
            except requests.exceptions.ConnectionError as exc:
                logger.error("ModelProvider connection error (attempt %d): %s", attempt, exc)
                if attempt == self.retries:
                    raise
                time.sleep(0.5)  # brief back‑off
            except requests.exceptions.Timeout as exc:
                logger.error("ModelProvider timeout (attempt %d): %s", attempt, exc)
                if attempt == self.retries:
                    raise
                time.sleep(0.5)
            except Exception as exc:
                logger.exception("ModelProvider unexpected error")
                raise
