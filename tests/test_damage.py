import pytest

from nuzlocke.damage import base_damage, select_stats, stab_multiplier, damage_will_roll
from nuzlocke.models import BaseStats, Move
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

def test_damage_with_roll():
    assert damage_will_roll(move="tackle", level=50, attacker_stats=90, defender_stats=70, attacker_types="water", defender_types="normal", roll=100) == 21