from nuzlocke.models import PokemonType as T
from nuzlocke.type_chart import type_multiplier


def test_electric_against_water_and_ground():
    assert type_multiplier(T.ELECTRIC, [T.WATER]) == 2.0            # Mudkip
    assert type_multiplier(T.ELECTRIC, [T.WATER, T.GROUND]) == 0.0  # Marshtomp