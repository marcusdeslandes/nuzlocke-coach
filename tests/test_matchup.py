from nuzlocke.matchup import (
    FirstMove,
    compare_speed,
    evaluate_move,
    hits_to_ko,
    pick_enemy_move,
    summarize_matchup,
)
from nuzlocke.models import BaseStats, TrainerPokemon
from nuzlocke.trainers import build_pokemon, load_trainers


def test_water_gun_is_a_guaranteed_ohko():
    assert hits_to_ko((40, 48), 35) == (1, 1)

def test_rock_throw_takes_three_or_four_hits():
    # 37/15 = 2.47 -> 3; 37/12 = 3.08  -> 4
    assert hits_to_ko((12, 15), 37) == (3, 4)

def test_no_damage_returns_none():
    assert hits_to_ko((0, 0), 35) is None

def test_zero_min_damage_has_no_upper_bound():
    # dano entre 0 e 1: o mínimo é 10 golpes; o máximo é indefinido
    assert hits_to_ko((0, 1), 10) == (10, None)

MUDKIP_STATS = BaseStats(
    hp=125, attack=90, defense=70,
    special_attack=70, special_defense=70, speed=60,
)

SLOW_STATS = BaseStats(
    hp=125, attack=90, defense=70,
    special_attack=70, special_defense=70, speed=30,
)

def test_faster_attacker_goes_first():
    assert compare_speed(MUDKIP_STATS, SLOW_STATS) == FirstMove.ATTACKER

def test_slower_attacker_goes_second():
    assert compare_speed(SLOW_STATS, MUDKIP_STATS) == FirstMove.DEFENDER

def test_equal_speed_is_a_tie():
    assert compare_speed(MUDKIP_STATS, MUDKIP_STATS) == FirstMove.TIE

def test_mudkip_vs_roxannes_geodude():
    mudkip = build_pokemon(TrainerPokemon(species="mudkip", level=12, moves=["tackle", "water-gun"]))
    geodude = build_pokemon(load_trainers()[0].party[0])
    water_gun = next(m for m in mudkip.moves if m.name == "water-gun")
    rock_throw = next(m for m in geodude.moves if m.name == "rock-throw")

    summary = summarize_matchup(mudkip, water_gun, geodude, rock_throw)

    assert summary.first_move == FirstMove.ATTACKER           # Speed 18 contra 13
    assert (summary.attacker_outcome.damage_min, summary.attacker_outcome.damage_max) == (40, 48)
    assert summary.attacker_outcome.hits_to_ko_min == 1       # derruba o Geodude (HP 35) de um golpe
    assert (summary.defender_outcome.damage_min, summary.defender_outcome.damage_max) == (12, 15)
    assert summary.defender_outcome.hits_to_ko_min == 3       # 37 / 15 = 2,47, arredondado para 3
    assert summary.defender_outcome.hits_to_ko_max == 4       # 37 / 12 = 3,08, arredondado para 4

def test_immune_move_has_no_hits_to_ko():
    mudkip = build_pokemon(TrainerPokemon(species="mudkip", level=12, moves=["tackle"]))
    gastly = build_pokemon(TrainerPokemon(species="gastly", level=12, moves=["lick"]))
    tackle = mudkip.moves[0]

    outcome = evaluate_move(mudkip, tackle, gastly)

    assert outcome.type_multiplier == 0.0
    assert outcome.damage_max == 0
    assert outcome.hits_to_ko_min is None
    assert outcome.hits_to_ko_max is None

def test_enemy_does_not_pick_self_destruct():
    wattson = {t.name: t for t in load_trainers()}["Wattson"]
    voltorb = build_pokemon(wattson.party[0])
    marshtomp = build_pokemon(
        TrainerPokemon(species="marshtomp", level=20, moves=["water-gun"])
    )
    assert pick_enemy_move(voltorb, marshtomp).name != "self-destruct"


def test_enemy_uses_self_destruct_if_it_is_the_only_move():
    voltorb = build_pokemon(
        TrainerPokemon(species="voltorb", level=20, moves=["self-destruct"])
    )
    marshtomp = build_pokemon(
        TrainerPokemon(species="marshtomp", level=20, moves=["water-gun"])
    )
    assert pick_enemy_move(voltorb, marshtomp).name == "self-destruct"