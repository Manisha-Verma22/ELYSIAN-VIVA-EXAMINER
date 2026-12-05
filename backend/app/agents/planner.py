"""AGENT 2 - Planner agent.

Input : viva context + KnowledgeBase (topics)
Output: VivaPlan = an ordered list of slots (topic, difficulty, focus)

Runs once, before the first question. The Question agent and the Adaptive
controller both depend on this plan.
"""

from .contracts import KnowledgeBase, PlanSlot, VivaContext, VivaPlan


def _ramp(count: int) -> list[str]:
    if count <= 1:
        return ["medium"]

    levels = []

    for index in range(count):
        position = index / (count - 1)
        levels.append("easy" if position < 0.35 else "medium" if position < 0.75 else "hard")

    return levels


class PlannerAgent:
    name = "planner"

    def run(self, ctx: VivaContext, knowledge: KnowledgeBase) -> VivaPlan:
        count = max(1, ctx.question_limit)
        # Keep startup quick: this deterministic plan needs no Gemini request.
        return self._with_rules(knowledge, count)

    def _with_rules(self, knowledge: KnowledgeBase, count: int) -> VivaPlan:
        topics = knowledge.topics or ["Core concepts"]
        levels = _ramp(count)

        slots = [
            PlanSlot(topic=topics[index % len(topics)], difficulty=levels[index])
            for index in range(count)
        ]

        return VivaPlan(slots=slots, source="rules")
