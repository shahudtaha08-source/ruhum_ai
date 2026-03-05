"""
study_planner.py  —  Ruhum AI
AI-powered study schedule generator.
"""

from brain import Brain
from memory import MemoryManager


class StudyPlanner:
    def __init__(self, brain: Brain, memory: MemoryManager):
        self.brain  = brain
        self.memory = memory

    def generate_plan(self, subject: str, days: int = 7) -> str:
        user_data = self.memory.get_long_term()
        name      = user_data.get("name", "the student")

        prompt = (
            f"Create a {days}-day study plan for {name} to learn: {subject}.\n"
            "Structure it day by day with:\n"
            "- Clear daily topics\n"
            "- Estimated study time per day\n"
            "- Short revision tasks\n"
            "- Motivational tip at the end\n"
            "Keep it practical and achievable."
        )

        system = (
            "You are an expert study coach. "
            "Create structured, realistic, motivating study plans."
        )

        return self.brain.think(prompt, system)
