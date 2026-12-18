import sys

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species

mudkip = fetch_species("golem")
print(mudkip.model_dump_json(indent=2))
print("Total: ", mudkip.base_stats.total)