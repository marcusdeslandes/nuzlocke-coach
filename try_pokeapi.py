import sys

import httpx

sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_species, fetch_move

# pokemon = fetch_species("mudkip")
# print(pokemon.model_dump_json(indent=2))
# print("Total: ", pokemon.base_stats.total)

# print(fetch_move("tackle"))
# print(fetch_move("growl"))
# print(fetch_move("swift"))
# print(fetch_move("slash"))

for name in ["tackle", "slash", "bite"]:
    data = httpx.get(f"https://pokeapi.co/api/v2/move/{name}").json()
    print(name, data["past_values"])