# from nuzlocke.models import EVs, IVs, Nature
# from nuzlocke.pokeapi import fetch_species
# from nuzlocke.stats import calculate_all_stats

# mudkip = fetch_species("mudkip")
# ivs = IVs(hp=31, attack=31, defense=31, special_attack=31, special_defense=31, speed=31)
# evs = EVs()

# # print(calculate_all_stats(mudkip.base_stats, ivs, evs, 50, Nature.ADAMANT))

# evs_high = EVs(hp=252, attack=252)
# print(calculate_all_stats(mudkip.base_stats, ivs, evs_high, 100, Nature.HARDY))

from nuzlocke.matchup import SELF_KO_MOVES

print(SELF_KO_MOVES)
print("self-destruct" in SELF_KO_MOVES)   # deve imprimir True