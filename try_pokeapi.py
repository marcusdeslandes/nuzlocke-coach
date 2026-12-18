import sys

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species

pokemon = fetch_species("mudkip")
print(pokemon.model_dump_json(indent=2))
print("Total: ", pokemon.base_stats.total)