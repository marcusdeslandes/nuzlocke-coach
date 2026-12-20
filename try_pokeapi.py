import sys
import time
import httpx

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species, fetch_move, CACHE_DIR, cached_get
from nuzlocke.models import Pokemon, Nature
from nuzlocke.stats import NATURE_EFFECTS, nature_modifier, calculate_hp, calculate_stat

print(calculate_hp(50, 31, 0, 50))
print(calculate_stat(70, 31, 0, 50, 1.0))
print(calculate_stat(50, 31, 0, 50, 1.0))
print(calculate_stat(40, 31, 0, 50, 1.0))

print(calculate_stat(70, 31, 0, 50, nature_modifier(Nature.ADAMANT, "attack")))
print(calculate_stat(50, 31, 0, 50, nature_modifier(Nature.ADAMANT, "special_attack")))

print(calculate_hp(50, 31, 252, 100))
print(calculate_stat(70, 31, 252, 100, 1.0))