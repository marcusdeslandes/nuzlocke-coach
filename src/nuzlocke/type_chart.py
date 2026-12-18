import json
from pathlib import Path

from nuzlocke.models import PokemonType

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "type_chart_gen3.json"

def load_type_chart() -> dict[PokemonType, dict[PokemonType, float]]:
    with open(DATA_PATH) as f:
        raw = json.load(f)
    return { PokemonType(atk): { PokemonType(dfn): f for dfn, f in row.items() } for atk, row in raw.items() }

TYPE_CHART = load_type_chart()

def type_multiplier(move_type: PokemonType, defender_types: list[PokemonType]) -> float:
    result = 1.0
    for defender_type in defender_types:
        result *= TYPE_CHART[move_type].get(defender_type, 1.0)
    return result