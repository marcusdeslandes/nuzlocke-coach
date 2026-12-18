import json
import sys
sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_type, get_gen3_relations, build_type_chart

from nuzlocke.type_chart import type_multiplier
from nuzlocke.models import PokemonType as T

print(type_multiplier(T.WATER, [T.FIRE]))
print(type_multiplier(T.WATER, [T.GRASS]))
print(type_multiplier(T.WATER, [T.FIRE, T.WATER]))
print(type_multiplier(T.FIRE, [T.GRASS, T.BUG]))
print(type_multiplier(T.ELECTRIC, [T.WATER, T.GROUND]))  # 0.0
print(type_multiplier(T.GHOST, [T.STEEL, T.NORMAL]))     # 0.0
print(type_multiplier(T.ROCK, [T.FLYING, T.BUG]))        # 4.0


for name in ["steel", "water", "ghost", "dark"]:
    data = fetch_type(name)
    relations = get_gen3_relations(data)
    print(name, [t["name"] for t in relations["half_damage_to"]])


# def save_type_chart(chart, path="data/type_chart_gen3.json"):
#     serializable = {
#         atk.value: {dfn.value: f for dfn, f in row.items()}
#         for atk, row in chart.items()
#     }
#     with open(path, "w") as f:
#         json.dump(serializable, f, indent=2)

# chart = build_type_chart()
# save_type_chart(chart)