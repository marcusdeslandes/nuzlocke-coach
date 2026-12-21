import pytest
from pydantic import ValidationError

from nuzlocke.models import BaseStats, EVs, IVs, Nature
from nuzlocke.stats import (
    calculate_all_stats,
    calculate_hp,
    calculate_stat,
    nature_modifier,
)


def test_hp_mudkip_level_50():
    assert calculate_hp(base=50, iv=31, ev=0, level=50) == 125

def test_adamant_raises_attack():
    modifier = nature_modifier(Nature.ADAMANT, "attack")
    assert calculate_stat(base=70, iv=31, ev=0, level=50, modifier=modifier)

def test_evs_total_over_510_is_rejected():
    with pytest.raises(ValidationError):
        EVs(hp=252, attack=252, defense=7)