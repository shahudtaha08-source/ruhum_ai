'''core/intent_router.py - lightweight rule-based intent routing for RuhumAI.

The router classifies incoming user messages into a small set of intents using plain
string matching / regular expressions.  It then decides whether to:
  * return a canned short answer (greeting, thanks, acknowledgement, goodbye)
  * forward the request to a plugin via ``PluginManager``
  * fall back to the normal ``Assistant`` which ultimately calls the Phi‑3 model.

All decisions are logged via the central ``logger``.  Any unexpected error in the
router is caught so that the assistant never crashes - the fallback is the
standard chat flow.
'''\n\nimport re\nimport time\nfrom typing import Tuple\n\nfrom logger import logger\n\n# Simple sets of words for direct shortcuts - case-insensitive matching\nGREETING_WORDS = {"hi", "hello", "hey", "good morning", "good afternoon", "good evening"}\nTHANKS_WORDS = {"thanks", "thank you", "thx", "appreciate"}\nACK_WORDS = {"ok", "okay", "sure", "got it", "alright"}\nBYE_WORDS = {"bye", "goodbye", "see you", "later"}\n\nclass IntentRouter:\n    """Classify a message and route it to the appropriate handler.
\n    Parameters
    ----------
    assistant : Assistant
        The normal chat assistant (calls Phi‑3 when needed).
    plugin_manager : PluginManager
        Manager for user‑installed plugins.
    """
\n    def __init__(self, assistant, plugin_manager):\n        self.assistant = assistant
        self.plugin_manager = plugin_manager
\n    # ------------------------------------------------------------------\n    def _detect_intent(self, message: str) -> Tuple[str, dict]:\n        """Return a tuple ``(intent, details)``.
\n        ``intent`` is one of ``greeting``, ``thanks``, ``ack``, ``bye``,
        ``plugin``, ``chat``.
\n        ``details`` may contain extra data such as the selected plugin name.
        """
        lowered = message.lower().strip()
\n        # Direct shortcuts (exact word match or startswith)\n        if any(lowered == g or lowered.startswith(g + " ") for g in GREETING_WORDS):
            return "greeting", {"confidence": 0.95}
        if any(lowered == t or lowered.startswith(t + " ") for t in THANKS_WORDS):
            return "thanks", {"confidence": 0.95}
        if any(lowered == a or lowered.startswith(a + " ") for a in ACK_WORDS):
            return "ack", {"confidence": 0.90}
        if any(lowered == b or lowered.startswith(b + " ") for b in BYE_WORDS):
            return "bye", {"confidence": 0.95}
\n        # Plugin detection - if the first token matches a loaded plugin name\n        loaded = self.plugin_manager.list_plugins()\n        if loaded:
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
\n        # Fallback - normal chat (may call the model)\n        return "chat", {"confidence": 0.30}
\n    # ------------------------------------------------------------------\n    def route(self, message: str, context: dict) -> str:
        """Route ``message`` and return the final response string.
\n        The method logs the detected intent, whether the model was used, and the
        elapsed time for the whole routing step.
        """
        start = time.time()
        try:
            intent, details = self._detect_intent(message)
            confidence = details.get("confidence", 0.0)
            logger.info("Intent detected: %s (confidence: %.2f)", intent, confidence)
\n            # Confidence-based routing decisions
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
            else:  # "chat"
                # Normal flow – build full prompt and call the model via Assistant
                response = self.assistant.respond(message, context)
                used_brain = True
\n            elapsed = time.time() - start
            logger.info(
                "Routing result - intent: %s, confidence: %.2f, used_brain: %s, time: %.3f s",
                intent,
                confidence,
                used_brain,
                elapsed,
            )
            return response
        except Exception as exc:\n            # Safety net – never let the router crash the whole request
            logger.exception("Intent routing failed, falling back to normal chat")
            # Fallback to normal assistant flow
            return self.assistant.respond(message, context)
