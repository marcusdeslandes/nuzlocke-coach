import pytest
from pydantic import ValidationError

from nuzlocke.models import BaseStats, EVs, IVs, Nature
from nuzlocke.stats import (
    calculate_all_stats,
    calculate_hp,
    calculate_stat,
    nature_modifier,
)

# Dados fixos para os testes: O Mudkip escrito à mão, sem depender da API
MUDKIP_BASE = BaseStats(
    hp=50, attack=70, defense=50, special_attack=50, special_defense=50, speed=40,
)

PERFECT_IVS = IVs(
    hp=31, attack=31, defense=31, special_attack=31, special_defense=31, speed=31,
)

NEUTRAL_NATURES = [
    Nature.HARDY, Nature.DOCILE, Nature.SERIOUS, Nature.BASHFUL, Nature.QUIRKY,
]

STATS = ["attack", "defense", "special_attack", "special_defense", "speed"]

def test_hp_mudkip_level_50():
    assert calculate_hp(base=50, iv=31, ev=0, level=50) == 125

def test_adamant_raises_attack():
    modifier = nature_modifier(Nature.ADAMANT, "attack")
    assert calculate_stat(base=70, iv=31, ev=0, level=50, modifier=modifier) == 99

def test_evs_total_over_510_is_rejected():
    with pytest.raises(ValidationError):
        EVs(hp=252, attack=252, defense=7)

@pytest.mark.parametrize("base, esperado", [
    (70, 90),   # Attack
    (50, 70),   # Defense, Sp.Atk, Sp.Def
    (40, 60),   # Speed
])

def test_stat_level_50_neutral(base, esperado):
    assert calculate_stat(base=base, iv=31, ev=0, level=50, modifier=1.0) == esperado

def test_hp_and_attack_level_100_with_evs():
    assert calculate_hp(base=50, iv=31, ev=252, level=100) == 304
    assert calculate_stat(base=70, iv=31, ev=252, level=100, modifier=1.0) == 239

# Calculate_all_stats por inteiro
def test_all_stats_mudkip_level_50_neutral():
    result = calculate_all_stats(MUDKIP_BASE, PERFECT_IVS, EVs(), 50, Nature.HARDY)
    assert result == BaseStats(
        hp=125, attack=90, defense=70, special_attack=70, special_defense=70, speed=60,
    )

def test_all_stats_with_adamant():
        result = calculate_all_stats(MUDKIP_BASE, PERFECT_IVS, EVs(), 50, Nature.ADAMANT)
        assert result.attack == 99
        assert result.special_attack == 63
        assert result.defense == 70     # os outros stats não mudam

# Natureaza neutra devolve 1.0 em tudo
@pytest.mark.parametrize("nature", NEUTRAL_NATURES)
@pytest.mark.parametrize("stat", STATS)
def test_neutral_nature_has_no_effect(nature, stat):
     assert nature_modifier(nature, stat) == 1.0

# HP não sofre natureza
def test_hp_is_not_affected_by_nature():
     neutral = calculate_all_stats(MUDKIP_BASE, PERFECT_IVS, EVs(), 50, Nature.HARDY)
     adamant = calculate_all_stats(MUDKIP_BASE, PERFECT_IVS, EVs(), 50, Nature.ADAMANT)
     assert neutral.hp == adamant.hp

# IVs inavlidos são recusados
def test_iv_above_31_is_rejected():
     with pytest.raises(ValidationError):
          IVs(hp=32, attack=0, defense=0, special_attack=0, special_defense=0, speed=0)

def test_ev_above_255_is_rejected():
     with pytest.raises(ValidationError):
          EVs(hp=300)