"""Small deterministic scenario runner used by the offline game UI and tests."""
from __future__ import annotations

from dataclasses import dataclass, field

from game.rules import SCORE_KEYS, apply_score_effects, composite_score
from game.scenarios import scenarios


@dataclass
class ScenarioRun:
    campaign_id: str
    scenario_id: str
    scores: dict[str, int] = field(default_factory=lambda: {key: 70 for key in SCORE_KEYS})
    flags: set[str] = field(default_factory=set)
    inspected: set[str] = field(default_factory=set)
    risk: int = 0
    mistakes: int = 0
    completed: bool = False
    decisions: list[dict] = field(default_factory=list)

    @property
    def scenario(self):
        return scenarios[self.scenario_id]

    def inspect(self, clue_id: str) -> bool:
        if clue_id not in {item["id"] for item in self.scenario["clues"]}:
            return False
        self.inspected.add(clue_id)
        return True

    def choose(self, action_id: str) -> dict:
        if self.completed:
            raise ValueError("Campaign already completed")
        if len(self.inspected) < 2:
            raise ValueError("Inspect at least two clues before deciding")
        action = next((item for item in self.scenario["actions"] if item["id"] == action_id), None)
        if action is None:
            raise ValueError("Action is not available in this scenario")
        self.scores = apply_score_effects(self.scores, action["score_effects"])
        state = action["state_changes"]
        self.flags.update(state.get("flags_add", []))
        self.risk = max(0, self.risk + state.get("risk_delta", 0))
        if action["risk"] == "HIGH":
            self.mistakes += 1
        self.decisions.append({"scenario_id": self.scenario_id, "action_id": action_id})
        result = {"action": action, "score": composite_score(self.scores), "scores": dict(self.scores)}
        next_scenario = action.get("next_scenario")
        for transition in action.get("conditional_transitions", []):
            if set(transition.get("required_flags", [])) <= self.flags:
                next_scenario = transition["next_scenario"]
                break
        if next_scenario:
            self.scenario_id = next_scenario
            self.inspected.clear()
        else:
            self.completed = True
        return result
