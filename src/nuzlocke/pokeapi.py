import httpx 
from nuzlocke.models import Species, BaseStats, PokemonType

def fetch_species(name: str) -> Species:
    response = httpx.get(f"https://pokeapi.co/api/v2/pokemon/{name.lower()}")
    response.raise_for_status()
    data = response.json()

    #tipos
    type_names = [entry["type"]["name"] for entry in data["types"]]

    stats_by_name = {entry["stat"]["name"].replace("-", "_"): entry["base_stat"] for entry in data["stats"]}

    abilities_by_name = [entry["ability"]["name"] for entry in data["abilities"] if not entry["is_hidden"]]

    return Species(
        id=data["id"],
        name=data["name"],
        types=type_names,
        base_stats=stats_by_name,
        abilities=abilities_by_name
    )