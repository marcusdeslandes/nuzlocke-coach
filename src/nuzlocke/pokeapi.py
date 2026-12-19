import httpx 
from nuzlocke.models import Species, BaseStats, PokemonType, Move

import json
from pathlib import Path

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "cache"
def cached_get(kind: str, name: str) -> dict:
    path = CACHE_DIR / kind / f"{name.lower()}.json"
    if path.exists():
        return json.loads(path.read_text())
    response = httpx.get(f"https://pokeapi.co/api/v2/{kind}/{name.lower()}")
    response.raise_for_status()
    data = response.json()

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))
    return data

#Busca a especie
def fetch_species(name: str) -> Species:
    data = cached_get("pokemon", name)

    #tipos
    type_names = [entry["type"]["name"] for entry in data["types"]]

    #stats
    stats_by_name = {entry["stat"]["name"].replace("-", "_"): entry["base_stat"] for entry in data["stats"]}

    #abilities
    abilities_by_name = [entry["ability"]["name"] for entry in data["abilities"] if not entry["is_hidden"]]

    return Species(
        id=data["id"],
        name=data["name"],
        types=type_names,
        base_stats=stats_by_name,
        abilities=abilities_by_name
    )

def fetch_type(name: str) -> dict:
    data = cached_get("type", name)

    return data


def get_gen3_relations(data: dict) -> dict:
    best_gen = None
    best_relation = None
    for entry in data["past_damage_relations"]:
        gen = int(entry["generation"]["url"].rstrip("/").split("/")[-1])
        if gen >= 3 and(best_gen is None or gen < best_gen):
            best_gen = gen
            best_relation = entry["damage_relations"]

    if best_relation is not None:
        return best_relation
    return data["damage_relations"]

def build_type_chart() -> dict[PokemonType, dict[PokemonType, float]]:
    valid_types = {t.value for t in PokemonType}
    chart = {}
    for attacker in PokemonType:
        data = fetch_type(attacker.value)
        relations = get_gen3_relations(data)
        chart[attacker] = {}
        for key, factor in [
            ("double_damage_to", 2.0),
            ("half_damage_to", 0.5),
            ("no_damage_to", 0.0),
        ]:
            for entry in relations[key]:
                if entry["name"] not in valid_types:
                    continue
                chart[attacker][PokemonType(entry["name"])] = factor
    return chart

EMERALD_GROUP = 6

def get_group_id(entry: dict) -> int:
    url = entry["version_group"]["url"]
    return int(url.rstrip("/").split("/")[-1])

def apply_gen3_values(data: dict) -> dict:
    # começa com os valores atuais
    values = {
        "power": data["power"],
        "accuracy": data["accuracy"],
        "pp": data["pp"],
        "type": data["type"]["name"],
    }

    later_entries = [e for e in data["past_values"] if get_group_id(e) > EMERALD_GROUP]
    later_entries = sorted(later_entries, key=get_group_id)

    for field in ["power", "accuracy", "pp", "type"]:
        for entry in later_entries:
            old_value = entry[field]
            if old_value is not None:
                if field == "type":
                    old_value = old_value["name"]
                values[field] = old_value
                break
    return values

def fetch_move(name: str) -> Move:
    data = cached_get("move", name)

    meta = data["meta"] or {}
    gen3 = apply_gen3_values(data)

    return Move(
        name=data["name"],
        type=gen3["type"],
        power=gen3["power"],
        accuracy=gen3["accuracy"],
        pp=gen3["pp"],
        critical_rate=meta.get("crit_rate", 0),
        is_status=data["damage_class"]["name"] == "status"
    )
