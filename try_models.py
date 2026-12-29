from nuzlocke.damage import calculate_damage
from nuzlocke.models import EVs, IVs, Nature
from nuzlocke.pokeapi import fetch_move, fetch_species
from nuzlocke.stats import calculate_all_stats
from nuzlocke.trainers import build_pokemon, load_trainers

TRAINER_IVS = IVs(
    hp=31, attack=31, defense=31, special_attack=31, special_defense=31, speed=31
)
TRAINER_EVS = EVs()

mudkip_species = fetch_species("mudkip")
mudkip_stats = calculate_all_stats(
    mudkip_species.base_stats, TRAINER_IVS, TRAINER_EVS, 12, Nature.HARDY
)
water_gun = fetch_move("water-gun")

print(mudkip_stats)

roxanne_geodude = build_pokemon(load_trainers()[0].party[0])
rock_throw = next(m for m in roxanne_geodude.moves if m.name == "rock-throw")

print(calculate_damage(12, rock_throw, roxanne_geodude.stats, mudkip_stats, roxanne_geodude.species.types, mudkip_species.types))

print(calculate_damage(12, water_gun, mudkip_stats, roxanne_geodude.stats, mudkip_species.types, roxanne_geodude.species.types))