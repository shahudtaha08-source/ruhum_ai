"""core/intent_router.py - lightweight rule-based intent routing for RuhumAI.

The router classifies incoming user messages into a small set of intents using plain
string matching / regular expressions.  It then decides whether to:
  * return a canned short answer (greeting, thanks, acknowledgement, goodbye)
  * forward the request to a plugin via ``PluginManager``
  * fall back to the normal ``Assistant`` which ultimately calls the Phi‑3 model.

All decisions are logged via the central ``logger``.  Any unexpected error in the
router is caught so that the assistant never crashes - the fallback is the
standard chat flow.
"""

import re
import time
from typing import Tuple

from logger import logger
from automation.app_control import execute_action

# Simple sets of words for direct shortcuts - case-insensitive matching
GREETING_WORDS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}
THANKS_WORDS = {"thanks", "thank you", "thx", "appreciate"}
ACK_WORDS = {"ok", "okay", "sure", "got it", "alright"}
BYE_WORDS = {"bye", "goodbye", "see you", "later"}

class IntentRouter:
    """Classify a message and route it to the appropriate handler.

    Parameters
    ----------
    assistant : Assistant
        The normal chat assistant (calls Phi‑3 when needed).
    plugin_manager : PluginManager
        Manager for user‑installed plugins.
    """

    def __init__(self, assistant, plugin_manager):
        self.assistant = assistant
        self.plugin_manager = plugin_manager

    # ------------------------------------------------------------------
    def _detect_intent(self, message: str) -> Tuple[str, dict]:
        """Return a tuple ``(intent, details)``.

        ``intent`` is one of ``greeting``, ``thanks``, ``ack``, ``bye``,
        ``plugin``, ``chat``.

        ``details`` may contain extra data such as the selected plugin name.
        """
        lowered = message.lower().strip()

        # Direct shortcuts (exact word match or startswith)
        if any(lowered == g or lowered.startswith(g + " ") for g in GREETING_WORDS):
            return "greeting", {"confidence": 0.95}
        if any(lowered == t or lowered.startswith(t + " ") for t in THANKS_WORDS):
            return "thanks", {"confidence": 0.95}
        if any(lowered == a or lowered.startswith(a + " ") for a in ACK_WORDS):
            return "ack", {"confidence": 0.90}
        if any(lowered == b or lowered.startswith(b + " ") for b in BYE_WORDS):
            return "bye", {"confidence": 0.95}

        # Plugin detection - if the first token matches a loaded plugin name
        loaded = self.plugin_manager.list_plugins()
        if loaded:
            first_token = lowered.split()[0]
            for name in loaded:
                if first_token == name.lower():
                    # everything after the plugin name is the query
                    query = message[len(first_token):].strip()
                    if query:  # Only high confidence if there's a query
                        confidence = 0.85
                    else:
                        confidence = 0.60  # Lower if just the plugin name
                    return "plugin", {"name": name, "query": query, "confidence": confidence}

        # Automation detection
        if "open notepad" in lowered:
            return "automation", {"action": "open_notepad", "confidence": 0.9}
        if "open calculator" in lowered or "launch calculator" in lowered:
            return "automation", {"action": "open_calculator", "confidence": 0.9}
        if "open browser" in lowered or "launch browser" in lowered:
            return "automation", {"action": "open_browser", "confidence": 0.9}
        if "open vs code" in lowered or "open vscode" in lowered or "launch vs code" in lowered:
            return "automation", {"action": "open_vscode", "confidence": 0.9}
        if "open folder" in lowered:
            # For simplicity, open Documents folder
            return "automation", {"action": "open_folder", "path": "C:\\Users\\shahu\\Documents", "confidence": 0.8}

        # Fallback - normal chat (may call the model)
        return "chat", {"confidence": 0.30}

    # ------------------------------------------------------------------
    def route(self, message: str, context: dict) -> str:
        """Route ``message`` and return the final response string.

        The method logs the detected intent, whether the model was used, and the
        elapsed time for the whole routing step.
        """
        start = time.time()
        try:
            intent, details = self._detect_intent(message)
            confidence = details.get("confidence", 0.0)
            logger.info("Intent detected: %s (confidence: %.2f)", intent, confidence)

            # Confidence-based routing decisions
            if intent == "plugin" and confidence < 0.70:
                # Low confidence plugin detection - fallback to chat
                logger.info("Plugin intent confidence too low (%.2f), falling back to chat", confidence)
                response = self.assistant.respond(message, context)
                used_brain = True
            elif intent == "greeting":
                response = "Hello! How can I help you today?"
                used_brain = False
            elif intent == "thanks":
                response = "You’re welcome!"
                used_brain = False
            elif intent == "ack":
                response = "Got it."
                used_brain = False
            elif intent == "bye":
                response = "Goodbye! Have a great day."
                used_brain = False
            elif intent == "plugin":
                name = details["name"]
                query = details["query"]
                response = self.plugin_manager.run(name, query)
                used_brain = False
            elif intent == "automation":
                if confidence >= 0.8:
                    success, msg = execute_action(details["action"], message, confidence, **{k: v for k, v in details.items() if k not in ["action", "confidence"]})
                    if success:
                        response = f"Action completed: {msg}"
                    else:
                        response = f"Action failed: {msg}"
                    used_brain = False
                else:
                    logger.info("Automation confidence too low (%.2f), falling back to chat", confidence)
                    response = self.assistant.respond(message, context)
                    used_brain = True
            else:  # "chat"
                # Normal flow – build full prompt and call the model via Assistant
                response = self.assistant.respond(message, context)
                used_brain = True

            elapsed = time.time() - start
            logger.info(
                "Routing result - intent: %s, confidence: %.2f, used_brain: %s, time: %.3f s",
                intent,
                confidence,
                used_brain,
                elapsed,
            )
            return response
        except Exception as exc:
            # Safety net – never let the router crash the whole request
            logger.exception("Intent routing failed, falling back to normal chat")
            # Fallback to normal assistant flow
            return self.assistant.respond(message, context)
