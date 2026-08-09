"""
document_brain.py  —  Ruhum AI
Store and query local text documents offline.
"""

import os, json
from datetime import datetime

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
KNOW_FILE = os.path.join(BASE_DIR, "memory", "knowledge_memory.json")


def _load() -> dict:
    if os.path.exists(KNOW_FILE):
        with open(KNOW_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save(data: dict):
    os.makedirs(os.path.dirname(KNOW_FILE), exist_ok=True)
    with open(KNOW_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


class DocumentBrain:
    def __init__(self, brain):
        self.brain = brain

    def store(self, name: str, content: str) -> dict:
        data = _load()
        key  = name.lower().replace(" ", "_")
        data[key] = {
            "name":       name,
            "content":    content,
            "saved_at":   datetime.now().isoformat(),
            "word_count": len(content.split()),
        }
        _save(data)
        return {"status": "saved", "key": key, "word_count": data[key]["word_count"]}

    def ask(self, question: str) -> str:
        data = _load()
        if not data:
            return "No documents stored yet. Please add a document first."

        # Extract keywords from question for better matching
        question_lower = question.lower()
        keywords = [word for word in question_lower.split() if len(word) > 2]

        # Score documents by keyword relevance
        doc_scores = {}
        for key, doc in data.items():
            content_lower = doc["content"].lower()
            score = 0
            for keyword in keywords:
                if keyword in content_lower:
                    score += content_lower.count(keyword)
            doc_scores[key] = score

        # Sort by relevance, take top 3 most relevant
        sorted_docs = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        relevant_docs = [data[key] for key, score in sorted_docs if score > 0]

        # If no relevant docs found, use all (but limit)
        if not relevant_docs:
            relevant_docs = list(data.values())[:2]  # fallback to first 2

        # build context from relevant docs (trim to avoid prompt overflow)
        context_parts = []
        total_words   = 0
        for doc in relevant_docs:
            words = doc["content"].split()
            if total_words + len(words) > 1500:  # reduced from 2000
                words = words[:max(0, 1500 - total_words)]
            snippet = " ".join(words)
            context_parts.append(f"[{doc['name']}]:\n{snippet}")
            total_words += len(words)
            if total_words >= 1500:
                break

        context = "\n\n".join(context_parts)
        prompt  = (
            f"Based on the following documents, answer this question:\n"
            f"Question: {question}\n\n"
            f"Documents:\n{context}\n\n"
            f"Answer:"
        )
        system = (
            "You are a document analysis assistant. "
            "Answer only from the provided documents. "
            "If the answer is not in the documents, say so clearly."
        )
        return self.brain.think(prompt, system)

    def list_documents(self) -> list:
        data = _load()
        return [{"key": k, "name": v["name"], "word_count": v["word_count"],
                 "saved_at": v["saved_at"]} for k, v in data.items()]
