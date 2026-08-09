"""
emotion.py  —  Ruhum AI
Detects emotional tone and provides response-style guidance.
"""

import re

EMOTION_KEYWORDS = {
    "happy":    ["happy", "excited", "great", "wonderful", "amazing", "love", "joy",
                 "fantastic", "awesome", "glad", "cheerful", "thrilled"],
    "sad":      ["sad", "unhappy", "depressed", "crying", "lonely", "miss", "hurt",
                 "heartbroken", "upset", "down", "blue", "grief"],
    "angry":    ["angry", "frustrated", "annoyed", "irritated", "furious", "hate",
                 "mad", "rage", "fed up"],
    "stressed": ["stressed", "anxious", "worried", "nervous", "overwhelmed", "panic",
                 "pressure", "tense", "exhausted", "burnout"],
    "confused": ["confused", "unsure", "lost", "stuck", "not sure", "what does",
                 "help me understand", "don't understand"],
}

RESPONSE_STYLE = {
    "happy":    "Match the user's cheerful tone in a calm, friendly way. Keep it grounded and not exaggerated.",
    "sad":      "Be gentle and supportive with simple language. Listen first, then offer help if asked.",
    "angry":    "Stay calm and factual. Acknowledge frustration without excessive reassurance.",
    "stressed": "Be concise and steady. Offer practical steps only if the user asks for them.",
    "confused": "Be clear and patient. Use simple words and avoid jargon.",
    "neutral":  "Be calm, natural, and concise.",
}


class EmotionDetector:
    def detect(self, text: str) -> str:
        text_lower = text.lower()
        scores = {e: 0 for e in EMOTION_KEYWORDS}
        for emotion, keywords in EMOTION_KEYWORDS.items():
            for kw in keywords:
                if re.search(r"\b" + re.escape(kw) + r"\b", text_lower):
                    scores[emotion] += 1
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "neutral"

    def get_style_hint(self, emotion: str) -> str:
        return RESPONSE_STYLE.get(emotion, RESPONSE_STYLE["neutral"])
