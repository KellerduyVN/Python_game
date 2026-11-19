"""Load and validate the authored, data-driven scenario campaign."""
from __future__ import annotations

import json
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "data" / "campaigns.json"


def load_scenarios(path: Path = DATA_FILE):
    payload = json.loads(path.read_text(encoding="utf-8"))
    scenario_map = {scenario["id"]: scenario for scenario in payload["scenarios"]}
    return payload["campaigns"], scenario_map


def validate_scenario_graph(scenarios: dict[str, dict]) -> list[str]:
    """Return graph defects; an ending is an explicit, reachable terminal node."""
    errors: list[str] = []
    grouped: dict[str, list[dict]] = {}
    for scenario in scenarios.values():
        grouped.setdefault(scenario["campaign_id"], []).append(scenario)
        if not scenario.get("actions") or not scenario.get("clues"):
            errors.append(f"{scenario['id']}: missing actions or clues")
        for action in scenario.get("actions", []):
            for target in [action.get("next_scenario"), *[row.get("next_scenario") for row in action.get("conditional_transitions", [])]]:
                if target is not None and target not in scenarios:
                    errors.append(f"{scenario['id']}: unknown transition {target}")
                elif target and scenarios[target]["campaign_id"] != scenario["campaign_id"]:
                    errors.append(f"{scenario['id']}: transition leaves campaign")
        targets = {target for action in scenario.get("actions", [])
                   for target in [action.get("next_scenario"), *[row.get("next_scenario") for row in action.get("conditional_transitions", [])]]
                   if target}
        if not targets and not scenario.get("ending"):
            errors.append(f"{scenario['id']}: accidental dead end")
        if targets and scenario.get("ending"):
            errors.append(f"{scenario['id']}: ending has outgoing transition")
    for campaign_id, nodes in grouped.items():
        starts = [node for node in nodes if node.get("start")]
        if len(starts) != 1:
            errors.append(f"{campaign_id}: expected one start node")
            continue
        seen: set[str] = set()
        stack = [starts[0]["id"]]
        while stack:
            current = stack.pop()
            if current in seen:
                continue
            seen.add(current)
            stack.extend(target for action in scenarios[current]["actions"]
                         for target in [action.get("next_scenario"),
                                        *[row.get("next_scenario") for row in action.get("conditional_transitions", [])]]
                         if target)
        missed = {n["id"] for n in nodes} - seen
        if missed:
            errors.append(f"{campaign_id}: unreachable nodes {', '.join(sorted(missed))}")
        if not any(n.get("ending") and n["id"] in seen for n in nodes):
            errors.append(f"{campaign_id}: no reachable ending")
    return errors


campaigns, scenarios = load_scenarios()
