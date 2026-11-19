from game.scenarios import campaigns, load_scenarios, validate_scenario_graph


def test_campaigns_have_at_least_five_meaningful_scenarios():
    campaign_data, scenario_data = load_scenarios()
    assert len(campaign_data) == 5
    assert len(scenario_data) >= 25
    for campaign in campaign_data:
        nodes = [s for s in scenario_data.values() if s["campaign_id"] == campaign["id"]]
        assert len(nodes) >= 5
        assert all(len(node["clues"]) >= 3 and len(node["actions"]) >= 3 for node in nodes)


def test_scenario_graphs_have_no_unreachable_nodes_or_accidental_dead_ends():
    _, scenario_data = load_scenarios()
    assert validate_scenario_graph(scenario_data) == []


def test_security_score_uses_documented_weights():
    from game.rules import composite_score

    assert composite_score({"confidentiality": 100, "integrity": 80, "availability": 60, "hygiene": 40}) == 72


def test_player_must_inspect_evidence_and_score_is_bounded():
    from game.engine import ScenarioRun

    run = ScenarioRun("phishing", "phishing-01")
    action = run.scenario["actions"][0]
    try:
        run.choose(action["id"])
    except ValueError as error:
        assert "two clues" in str(error)
    else:
        raise AssertionError("a decision without evidence must be rejected")
    assert run.inspect(run.scenario["clues"][0]["id"])
    assert run.inspect(run.scenario["clues"][1]["id"])
    run.choose(action["id"])
    assert all(0 <= value <= 100 for value in run.scores.values())
    assert run.scenario_id == action["next_scenario"]
