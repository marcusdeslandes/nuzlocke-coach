from nuzlocke.damage import stab_multiplier
from nuzlocke.models import PokemonType as T


def test_stab_applies_when_types_match():
    assert stab_multiplier(T.WATER, [T.WATER]) == 1.5

def test_stab_does_not_apply_for_different_type():
    assert stab_multiplier(T.NORMAL, [T.WATER]) == 1.0

def test_stab_works_with_dual_type_attacker():
    assert stab_multiplier(T.FLYING, [T.FIRE, T.FLYING]) == 1.5