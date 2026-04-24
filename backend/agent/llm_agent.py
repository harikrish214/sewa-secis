from .strategies import greedy, conservative
from .memory import Memory
import random

class LLMAgent:
    def __init__(self):
        self.memory = Memory()

    def act(self, state):
        mode = random.choice(["adaptive", "greedy", "conservative"])

        if mode == "greedy":
            target = greedy(state)
            reason = "Greedy: highest severity"
        elif mode == "conservative":
            target = conservative(state)
            reason = "Conservative: low risk"
        else:
            target = greedy(state)
            reason = "Adaptive: balancing risk"

        return {
            "action": "dispatch ambulance",
            "target": target,
            "reason": reason
        }

    def reflect(self):
        failures = self.memory.recent_failures()

        if len(failures) > 3:
            return "System struggling: too many high severity incidents ignored. Strategy needs adjustment."

        return "System stable. Current strategy effective."
