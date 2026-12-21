import sys
import time
import httpx

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species, fetch_move, CACHE_DIR, cached_get
from nuzlocke.models import Pokemon, Nature, EVs, IVs
from nuzlocke.stats import NATURE_EFFECTS, nature_modifier, calculate_hp, calculate_stat

# print(EVs(hp=252, attack=252, defense=6))
# print(EVs(hp=252, attack=252, defense=7))
# print(EVs(hp=300))
print(IVs(hp=32, attack=0, defense=0, special_attack=0, special_defense=0, speed=0))