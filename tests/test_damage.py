import pytest

from nuzlocke.damage import (
    base_damage,
    calculate_damage,
    damage_with_roll,
    select_stats,
    stab_multiplier,
)
from nuzlocke.matchup import compare_speed, hits_to_ko
from nuzlocke.models import BaseStats, FirstMove, Move, StatusCondition
from nuzlocke.models import PokemonType as T

ATTACKER = BaseStats(
    hp=100, attack=90, defense=60, special_attack=70, special_defense=50, speed=40,
)
DEFENDER = BaseStats(
    hp=100, attack=10, defense=80, special_attack=20, special_defense=65, speed=30
)

def test_physical_move_uses_attack_and_defense():
    tackle = Move(name="tackle", type="normal", power=35, accuracy=95, pp=30, critical_rate=0)
    assert select_stats(tackle, ATTACKER, DEFENDER) == (90, 80)

def test_special_move_uses_special_stats():
    water_gun = Move(name="water-gun", type="water", power=40, accuracy=100, pp=25, critical_rate=0)
    assert select_stats(water_gun, ATTACKER, DEFENDER) == (70, 65)

def test_dark_move_is_special_in_gen3():
    bite = Move(name="bite", type="dark", power=60, accuracy=100, pp=25, critical_rate=0)
    assert select_stats(bite, ATTACKER, DEFENDER) == (70, 65)

def test_stats_move_is_rejected():
    growl = Move(name="growl", type="normal", pp=40, critical_rate=0, is_status=True)
    with pytest.raises(ValueError):
        select_stats(growl, ATTACKER, DEFENDER)

def test_stab_applies_when_types_match():
    assert stab_multiplier(T.WATER, [T.WATER]) == 1.5

def test_stab_does_not_apply_for_different_type():
    assert stab_multiplier(T.NORMAL, [T.WATER]) == 1.0

def test_stab_works_with_dual_type_attacker():
    assert stab_multiplier(T.FLYING, [T.FIRE, T.FLYING]) == 1.5

def test_base_damage_level_50():
    # nivel 50: 2*50//5 + 2 = 22; 22*35*90 = 69300. //70 = 990; // 50 = 19
    assert base_damage(level=50, power=35, attack=90, defense=70) == 19

def test_base_damage_level_13_truncates():
    # nivel 13: 2*13//5 + 2 = 5 + 2 = 7 (e não 7,2); 7*40*50 = 14000; //40 = 350; //50 = 7
    assert base_damage(level=13, power=40, attack=50, defense=40) == 7

MUDKIP_REAL = BaseStats(
    hp=125, attack=90, defense=70,
    special_attack=70, special_defense=70, speed=60,
)
EEVEE_REAL = BaseStats(
    hp=130, attack=75, defense=70,
    special_attack=65, special_defense=85, speed=75,
)
TACKLE = Move(name="tackle", type="normal", power=35, accuracy=95, pp=35, critical_rate=0)
WATER_GUN = Move(name="water-gun", type="water", power=40, accuracy=100, pp=25, critical_rate=0)
GROWL = Move(name="growl", type="normal", pp=40, critical_rate=0, is_status=True)


def test_tackle_neutral_max_roll():
    # base 19 + 2 = 21; sem STAB (Water usando Normal); Normal vs Normal = 1.0
    assert damage_with_roll(50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100) == 21


def test_tackle_neutral_min_roll():
    # 21 * 85 // 100 = 17
    assert damage_with_roll(50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 85) == 17


def test_water_gun_has_stab():
    # especial: 22*40*70//70//50 = 17; +2 = 19; STAB 19*15//10 = 28
    assert damage_with_roll(50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100) == 24


def test_super_effective_against_two_types():
    # 28 * 2 (Fire) = 56; 56 * 2 (Rock) = 112
    assert damage_with_roll(50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.FIRE, T.ROCK], 100) == 96


def test_immune_target_takes_no_damage():
    # Normal contra Ghost = 0.0
    assert damage_with_roll(50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.GHOST], 100) == 0


def test_status_move_deals_no_damage():
    assert damage_with_roll(50, GROWL, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100) == 0

def test_fixed_damage_move_is_not_supported_yet():
    seismic_toss = Move(name="seismic-toss", type="fighting", pp=20, critical_rate=0)
    assert damage_with_roll(50, seismic_toss, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100) == 0

def test_tackle_damage_range():
    assert calculate_damage(50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL]) == (17, 21)

def test_water_gun_damage_range():
    assert calculate_damage(50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL]) == (20, 24)

def test_damage_range_is_ordered():
    low, high = calculate_damage(50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL])
    assert low <= high

def test_tackle_matches_damage_calculator():
    # Fonte: calculadora de dano da Gen 3 (Smogon), Mudkip nível 50 (Hardy, IVs 31, EVs 0)
    # contra Eevee nível 50 (Hardy, IVs 31, EVs 0), sem item nem clima: 17 a 21
    assert calculate_damage(50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL]) == (17, 21)


def test_water_gun_matches_damage_calculator():
    # Mesma fonte e mesmo setup, Water Gun com poder 40 e STAB: 20 a 24
    assert calculate_damage(50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL]) == (20, 24)

def test_burn_halves_physical_damage():
    # base 19 // 2 = 9; + 2 = 11
    assert damage_with_roll(
        50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100, attacker_status=StatusCondition.BURN,
    ) == 11

def test_burn_does_not_affect_special_damage():
    # Water gun vs Eevee: base: 22*40*70//85//50 = 14; + 2 = 16; STAB 16*15//10 = 24
    assert damage_with_roll(
        50, WATER_GUN, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100, attacker_status=StatusCondition.BURN,
    ) == 24

def test_physical_damage_without_burn_is_higher():
    # Mesmo golpe, sem queimadura: 19 + 2 = 21
    assert damage_with_roll(
        50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL], 100,
    ) == 21

def test_calculate_damage_applies_burn():
    # Tackle queimado vs Eevee: máximo 11 (roll 100); mínimo 11*85//100 = 9
    assert calculate_damage(
        50, TACKLE, MUDKIP_REAL, EEVEE_REAL, [T.WATER], [T.NORMAL],
        attacker_status=StatusCondition.BURN,
    ) == (9, 11)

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