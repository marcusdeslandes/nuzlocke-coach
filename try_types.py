import sys
sys.path.insert(0, "src")

from nuzlocke.type_chart import type_multiplier
from nuzlocke.models import PokemonType as T

print(type_multiplier(T.WATER, [T.FIRE]))
print(type_multiplier(T.WATER, [T.GRASS]))
print(type_multiplier(T.WATER, [T.FIRE, T.WATER]))
print(type_multiplier(T.FIRE, [T.GRASS, T.BUG]))
