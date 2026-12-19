import sys
import time
import httpx

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species, fetch_move, CACHE_DIR, cached_get
from nuzlocke.models import Pokemon

print(fetch_move("tackle"))
print(fetch_species("mudkip"))
print(fetch_move("bite").category)