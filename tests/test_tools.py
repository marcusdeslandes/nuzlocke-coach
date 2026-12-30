from nuzlocke.tools import get_trainer, matchup


def test_get_trainer_returns_roxanne():
    result = get_trainer("roxanne")
    assert result["name"] == "Roxanne"
    assert len(result["party"]) == 3


def test_get_trainer_unknown_returns_error():
    result = get_trainer("ninguem")
    assert "error" in result
    assert "Roxanne" in result["available"]


def test_matchup_mudkip_vs_first_geodude():
    result = matchup("Roxanne", 1, "mudkip", 12, "water-gun")
    assert result["first_move"] == "attacker"
    assert result["attacker_outcome"]["damage_min"] == 40
    assert result["attacker_outcome"]["damage_max"] == 48
    assert result["attacker_outcome"]["hits_to_ko_min"] == 1
    assert result["defender_outcome"]["move"] in ("rock-throw", "rock-tomb")
    assert "assumptions" in result


def test_matchup_unknown_trainer_returns_error():
    assert "error" in matchup("ninguem", 1, "mudkip", 12, "water-gun")


def test_matchup_slot_out_of_range_returns_error():
    assert "error" in matchup("Roxanne", 9, "mudkip", 12, "water-gun")


def test_matchup_unknown_species_returns_error():
    assert "error" in matchup("Roxanne", 1, "naoexiste", 12, "water-gun")

