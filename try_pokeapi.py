import sys

import httpx

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species, fetch_move
from nuzlocke.models import Pokemon

mudkip = fetch_species("mudkip")

print(Pokemon(species=mudkip, level=5, current_hp=20, max_hp=20, ability="torrent", moves=[]))
