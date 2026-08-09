"""core/intent_router.py - lightweight rule-based intent routing for RuhumAI.

The router classifies incoming user messages into a small set of intents using plain
string matching / regular expressions.  It then decides whether to:
  * return a canned short answer (greeting, thanks, acknowledgement, goodbye)
  * forward the request to a plugin via ``PluginManager``
CATEGORY_RESPONSE_POOLS = {
    "greeting": [
        "Hey! Kaisa din?",
        "Oho, salaam!",
        "Aray, hello! Kya chal raha hai?",
        "Nice — batao ek line?",
        "Hey yaar, short update?",
        "Salaam! Ready?",
        "Oho! Kis mood mein ho?",
        "Hmm, kya naya?",
        "Hi! Batao seedha, main sunn raha hoon.",
        "Aray, aaj ka plan?",
        "Oho 👀 Kuch interesting?",
        "Hey — seedha bolo, help karun?",
        "Salaam — ek word mood ka.",
        "Yaar, kya chal raha?",
        "Hmm, bolo — main hoon.",
        "Hi! Ek choti baat batao.",
        "Oho 😄 Kaisa lag raha?",
        "Hey — kuch chahiye?",
        "Chalo, batao ek line.",
        "Aray, ready ho?",
    ],
    "casual": [
        "Oho — batao thoda aur (short).",
        "Hmm, acha — kaisa laga?",
        "Yaar, interesting — kya feel hua?",
        "Nice 😄 Thoda simple batao.",
        "Aray, next kya?",
        "Oho — short batao.",
        "Hmm, plan banega?",
        "Nice — ek line aur?",
        "Yaar, cool idea.",
        "Oho, mood set — kya karna chahoge?",
        "Hmm, choti suggestion chahoge?",
        "Aray, simple raho — kya chaho?",
        "Nice — bas yahi batao.",
        "Oho 👀 thoda detail (short).",
        "Yaar, mazay ka idea.",
        "Hmm, next step kya?",
        "Nice — ek small action choose karo.",
        "Aray, chill — kya pasand?",
        "Oho, fun lag raha — plan?",
        "Hmm, batao ek next step.",
    ],
    "coding": [
        "Nice 🔥 Kis type ki coding pasand hai?",
        "Oho, web ya mobile?",
        "Yaar, kaunsi language?",
        "Hmm, bug ya feature?",
        "Aray, chota goal batao.",
        "Nice — quick fix try karte hain.",
        "Oho 👀 koi error?",
        "Yaar, repo batao — kya setup?",
        "Nice — architecture ya code help?",
        "Hmm, tests chahiye?",
        "Aray, naming rule lagao.",
        "Nice — mini task set karte hain.",
        "Oho, automation banana hai? 🔥",
        "Yaar, debug karna pasand?",
        "Hmm, code readable rakhna best.",
        "Nice — refactor karna hai?",
        "Oho, koi lib issue?",
        "Yaar, performance ya clarity?",
        "Hmm, short checklist banaun?",
        "Nice — step 1 kya hai?",
    ],
    "stress": [
        "Aray, yeh heavy lagta hai.",
        "Hmm, ek deep breath?",
        "Yaar, chota break le lo — 1 min.",
        "Oho, priority choose karo.",
        "Nice — tiny action, 2 min.",
        "Hmm, sabse pareshan kya hai?",
        "Aray, simplify — pehla step?",
        "Yaar, thoda rest le lo.",
        "Oho, breathing trick try karo.",
        "Hmm, main hoon — ek line batao.",
        "Nice — doable cheez choose karo.",
        "Aray, chota target set karo.",
        "Yaar, step-by-step chalo — pehla?",
        "Hmm, break + small task = progress.",
        "Oho, easy win choose karo.",
        "Aray, kam karo aur relax.",
        "Yaar, short pause lo.",
        "Hmm, soothing idea chahoge?",
        "Oho 😌 walk try karo.",
        "Nice — ek tiny celebrate karo."
    ],
    "motivation": [
        "Nice 🔥 Chota goal set karo.",
        "Oho — ek tiny step.",
        "Yaar, start 5 minutes.",
        "Hmm, small win karte hain.",
        "Aray, quick todo banao.",
        "Nice — 10 minute sprint.",
        "Oho 👀 first step kya?",
        "Yaar, bas start karo.",
        "Hmm, celebrate small wins.",
        "Nice — timer rakhun?",
        "Aray, short plan banao.",
        "Oho, tiny habit try karo.",
        "Yaar, keep it simple.",
        "Hmm, push 5 min.",
        "Nice 😄 ek step complete karo.",
        "Aray, focus one thing.",
        "Oho, ready? Step one.",
        "Yaar, small wins add up.",
        "Hmm, timer set karoge?",
        "Nice — start karte hain."
    ],
    "loneliness": [
        "Aray, yeh tough hai.",
        "Hmm, main sun raha — bolo.",
        "Yaar, choti activity try karo.",
        "Oho, kisi ko message bhejo?",
        "Nice — ek short connection idea.",
        "Aray, short chat chahoge?",
        "Hmm, likh do — main padhta hoon.",
        "Yaar, creative task try karo.",
        "Oho 😌 walk ya call try karo.",
        "Nice — text a friend.",
        "Aray, kuch share karna chahoge?",
        "Hmm, koi hobby batao.",
        "Yaar, warm routine banao.",
        "Oho, main hoon — bolo.",
        "Nice — safe idea try karo.",
        "Aray, small reach-out plan.",
        "Hmm, kuch light karna chahoge?",
        "Yaar, comforting playlist chalu karo.",
        "Oho, short writing prompt?",
        "Nice — chota message bhejo."
    ],
    "preferences": [
        "Oho, {preference} — kab se?",
        "Nice — {preference} ka best part kya?",
        "Aray, {preference} aapko kaise lagta?",
        "Hmm, {preference} relax karta ya energize?",
        "Yaar, {preference} daily ya kabhi kabhi?",
        "Oho 😄 favorite moment of {preference}?",
        "Nice — kaunsa element pasand?",
        "Aray, {preference} ke saath koi yaad?",
        "Hmm, short story about {preference}?",
        "Yaar, kisne introduce kiya {preference}?",
        "Oho, {preference} se kya match karta?",
        "Nice — tip chahoge {preference} pe?",
        "Aray, {preference} routine hai?",
        "Hmm, energy milti hai kya?",
        "Yaar, mood se juda hai kya?",
        "Oho, ek quick tip doon?",
        "Nice — personal hobby hai kya?",
        "Aray, ritual koi hai?",
        "Hmm, ek short memory batao.",
        "Nice — bas ek line do."
    ],
    "projects": [
        "Oho 👀 Project ka goal kya?",
        "Nice — personal ya team?",
        "Aray, timeline simple batao.",
        "Hmm, chalo ek tiny roadmap banate.",
        "Oho, pehla deliverable kya hoga?",
        "Yaar, sabse zaruri feature kaun?",
        "Nice — teamwork ya solo?",
        "Aray, quick idea do — kya next?",
        "Hmm, resources chahiye?",
        "Oho, simple rakhe ya ambitious?",
        "Nice — initial version pe focus.",
        "Aray, deadline hai kya?",
        "Hmm, user feedback chahiye kya?",
        "Oho, audience kaun?",
        "Yaar, checklist chahoge?",
        "Nice — lightweight plan doon?",
        "Aray, next week start karoge?",
        "Hmm, kisko help karne ke liye?",
        "Oho, tool ya platform batao.",
        "Nice — koi challenge abhi?",
    ],
    "islamic": [
        "MashAllah — kya specific chahoge?",
        "Acha sawal. Dua, salah, ya Quran?",
        "Aray, spiritual ya practical help?",
        "Oho, kisi practice pe baat karna?",
        "Hmm, Ramadan ya salah par baat?",
        "MashAllah — Quranic guidance chahoge?",
        "Aapka iraada achha hai — koi ayat?",
        "Oho, zikr idea doon?",
        "Alhamdulillah — practice improve karna chahoge?",
        "Aray, prayer routine batao.",
        "Hmm, fasting ya Quran se sawaal?",
        "Oho, small daily ritual idea doon?",
        "Acha — iman mazboot karna chahoge?",
        "Yaar, special ibadat ki tayari?",
        "Hmm, zikr ya dua mein madad chahoge?",
        "Oho, focused prayer idea doon?",
        "Aray, daily routine improve karna?",
        "MashAllah — koi verse samajhna chahoge?",
        "Hmm, ibadat schedule simple rakhna?",
        "Oho, main madad kar sakta hoon."
    ],
    "thanks": [
        "Nice — koi aur madad chahiye?",
        "Aray, kabhi bhi bol dena.",
        "Oho, khushi hui sunke.",
        "Hmm, chalo agli baar bhi dekhenge.",
        "Yaar, agar chahiye toh batao.",
        "Nice — ek aur tip doon?",
        "Aray, koi aur sawaal?",
        "Oho, main yahin hoon.",
        "Hmm, choti strategy banana hai?",
        "Nice — anytime."
    ],
    "ack": [
        "Got it — next step?",
        "Aray, chalo plan thoda sa clear karein.",
        "Hmm, follow-up chahoge?",
        "Oho, main ready hoon.",
        "Yaar, aage badhna hai toh bolo."
    ],
    "bye": [
        "Bye! Apna khayal rakhna.",
        "Oho, phir milte hain.",
        "Yaar, take care.",
        "Hmm, see you — jab chaho aao.",
        "Nice — next time milte hain."
    ]
}
        "You’re very welcome. Do you want another useful tip?",
        "That’s fine. Kya aap abhi koi aur sawaal poochna chahenge?",
        "It’s okay, I’m here. Kya koi aur cheez aapko pareshan kar rahi hai?",
        "Good to know. Kya aap ab koi choti strategy banana chahenge?",
        "Sure, anytime. Kya aap thoda aur explore karna chahenge?"
    ],
    "ack": [
        "Got it. Kya aap abhi next step pe aana chahte ho?",
        "Understood. Kya main aapka plan thoda aur clear karun?",
        "Alright. Kya aap kisi follow-up idea chahenge?",
        "Okay, I’m ready when you are.",
        "Perfect. Kya is silsile mein aage badhna pasand karoge?"
    ],
    "bye": [
        "Goodbye! Take care and reach out when you want.",
        "Farewell. I’m here whenever you need a quick hand.",
        "See you later. May your day go smoothly.",
        "Bye for now. Let me know when you’re ready to continue.",
        "Take care! If you want, I can help plan your next step next time."
    ]
}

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
        self.response_history = []
        self.max_history = 10

    # ------------------------------------------------------------------
    def _detect_intent(self, message: str) -> Tuple[str, dict]:
        """Return a tuple ``(intent, details)``.

        ``intent`` is one of ``greeting``, ``thanks``, ``ack``, ``bye``,
        ``plugin``, ``automation``, ``greeting``, ``casual``, ``coding``,
        ``stress``, ``motivation``, ``loneliness``, ``preferences``, ``projects``,
        ``islamic``, ``chat``.

        ``details`` may contain extra data such as the selected plugin name.
        """
        lowered = message.lower().strip()
        normalized = re.sub(r"[^\w\s]", " ", lowered)
        normalized = re.sub(r"\s+", " ", normalized).strip()

        # Direct shortcuts (exact word match or startswith)
        if any(normalized == g or normalized.startswith(g + " ") for g in GREETING_WORDS):
            return "greeting", {"confidence": 0.95}
        if any(normalized == t or normalized.startswith(t + " ") for t in THANKS_WORDS):
            return "thanks", {"confidence": 0.95}
        if any(normalized == a or normalized.startswith(a + " ") for a in ACK_WORDS):
            return "ack", {"confidence": 0.90}
        if any(normalized == b or normalized.startswith(b + " ") for b in BYE_WORDS):
            return "bye", {"confidence": 0.95}

        # Plugin detection - if the first token matches a loaded plugin name
        loaded = self.plugin_manager.list_plugins()
        if loaded:
            first_token = lowered.split()[0]
            for name in loaded:
                if first_token == name.lower():
                    query = message[len(first_token):].strip()
                    confidence = 0.85 if query else 0.60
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
            return "automation", {"action": "open_folder", "path": "C:\\Users\\shahu\\Documents", "confidence": 0.8}

        # Preference detection
        if re.search(r"\b(i like|i love|favorite|favourite|my favourite|my favorite)\b", lowered):
            preference = self._extract_preference_item(lowered)
            return "preferences", {"confidence": 0.95, "preference": preference}

        # Intent categories for more realistic responses
        if re.search(r"\b(code|coding|programming|python|javascript|java|dev|engineer|script|app|software)\b", normalized):
            return "coding", {"confidence": 0.90}
        if re.search(r"\b(stress|stressed|anxious|overwhelmed|pressure|burnout|frustrated|tired|daunt)\b", normalized):
            return "stress", {"confidence": 0.90}
        if re.search(r"\b(motiv\w*|inspir\w*|energy|drive|goal|ambition|push|spark|encourag\w*|momentum|confidence)\b", normalized):
            return "motivation", {"confidence": 0.90}
        if re.search(r"\b(lonely|alone|isolated|nobody|friendless|miss people|just me|solitude)\b", normalized):
            return "loneliness", {"confidence": 0.90}
        if re.search(r"\b(project|build|launch|idea|startup|homework|plan|goal|prototype|design|feature)\b", normalized):
            return "projects", {"confidence": 0.88}
        if re.search(r"\b(prayer|salah|dua|quran|allah|ramadan|eid|hajj|islam|mosque|zakat|hadith|masjid)\b", normalized):
            return "islamic", {"confidence": 0.92}
        if re.search(r"\b(how are you|what's up|whats up|what are you doing|what's new|sup|nice to meet you|good to see you)\b", normalized):
            return "casual", {"confidence": 0.85}

        # Fallback - normal chat (may call the model)
        return "chat", {"confidence": 0.30}

    # ------------------------------------------------------------------
    def _extract_preference_item(self, lowered: str) -> str:
        match = re.search(r"\b(?:i like|i love|my favourite|my favorite|favorite|favourite)\b\s*(.*)", lowered)
        if not match:
            return "that"
        item = match.group(1).strip()
        if not item:
            return "that"
        item = re.split(r"[.?!,;]\s*|\band\b|\bor\b", item)[0].strip()
        item = re.sub(r"^(the|a|an)\s+", "", item)
        return item or "that"

    def _format_response(self, template: str, details: dict) -> str:
        if "{preference}" in template:
            preference = details.get("preference") or "that"
            return template.format(preference=preference)
        return template

    def _add_to_history(self, response: str) -> None:
        self.response_history.append(response)
        if len(self.response_history) > self.max_history:
            self.response_history.pop(0)

    def _select_response(self, category: str, details: dict) -> str:
        pool = CATEGORY_RESPONSE_POOLS.get(category, CATEGORY_RESPONSE_POOLS["casual"])
        available = pool.copy()
        random.shuffle(available)

        for template in available:
            response = self._format_response(template, details)
            if response not in self.response_history:
                self._add_to_history(response)
                logger.debug("[RESPONSE_POOL] category=%s response=%s", category, response)
                return response
            logger.debug("[REPEAT_PREVENTION] skipped duplicate=%s", response)

        # If all recent responses were used, choose any random option and still track it.
        response = self._format_response(random.choice(pool), details)
        self._add_to_history(response)
        logger.debug("[RESPONSE_POOL] category=%s repeated_response=%s", category, response)
        return response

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
            logger.info("[INTENT] %s (confidence: %.2f)", intent, confidence)

            # Confidence-based routing decisions
            if intent == "plugin" and confidence < 0.70:
                logger.info("Plugin intent confidence too low (%.2f), falling back to chat", confidence)
                response = self.assistant.respond(message, context)
                used_brain = True
            elif intent in CATEGORY_RESPONSE_POOLS:
                response = self._select_response(intent, details)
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
