import sys
sys.path.insert(0, "src")

from nuzlocke.pokeapi import fetch_type, get_gen3_relations

from nuzlocke.type_chart import type_multiplier
from nuzlocke.models import PokemonType as T

print(type_multiplier(T.WATER, [T.FIRE]))
print(type_multiplier(T.WATER, [T.GRASS]))
print(type_multiplier(T.WATER, [T.FIRE, T.WATER]))
print(type_multiplier(T.FIRE, [T.GRASS, T.BUG]))


for name in ["steel", "water", "ghost", "dark"]:
    data = fetch_type(name)
    relations = get_gen3_relations(data)
    print(name, [t["name"] for t in relations["half_damage_to"]])