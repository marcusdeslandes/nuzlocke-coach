import json
from pathlib import Path

from nuzlocke.models import PokemonType

# Caminho do JSON gerado por build_type_chart: raiz/data/type_chart_gen3.json
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "type_chart_gen3.json"

def load_type_chart() -> dict[PokemonType, dict[PokemonType, float]]:
    """Lê o JSON e converte as chaves de texto de volta para PokemonType."""
    with open(DATA_PATH) as f:
        raw = json.load(f)
    return { PokemonType(atk): { PokemonType(dfn): f for dfn, f in row.items() } for atk, row in raw.items() }

# Carregada uma vez, quando o módulo é importado
TYPE_CHART = load_type_chart()

def type_multiplier(move_type: PokemonType, defender_types: list[PokemonType]) -> float:
    """Multiplicador de dano de um golpe contra um defensor de 1 ou 2 tipos.
    
    Contra dois tipos os fatores se MULTIPLICAM: 2 x 2 = 4 (super efetivo duplo),
    2 x 0 = 0 (uma imunidade anula tudo). O que não está na tabela vale 1.0.
    """
    result = 1.0
    for defender_type in defender_types:
        result *= TYPE_CHART[move_type].get(defender_type, 1.0)
    return result