import sys
sys.path.insert(0, "src")

from nuzlocke.models import (BaseStats, Move, Species, Pokemon, PokemonType)

stats = BaseStats(hp=50, attack=70, defense=50, special_attack=50, special_defense=50, speed=40)

print("Total:", stats.total)

mudkip = Species(
    id=258,
    name="Mudkip",
    types=[PokemonType.WATER],
    base_stats=stats,
    abilities=["torrent"],
)

tackle = Move(name="Tackle", type=PokemonType.NORMAL, power=35, accuracy= 95, pp=35, critical_rate=0)

meu_mudkip = Pokemon(
    species=mudkip,
    nickname="Gotinha",
    level=5,
    current_hp=20,
    max_hp=20,
    ability="torrent",
    moves=[tackle],
    status_condition=None
)

print(meu_mudkip.model_dump_json(indent=2))

