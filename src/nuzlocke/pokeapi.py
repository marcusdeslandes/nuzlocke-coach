import json
from pathlib import Path

import httpx 

from nuzlocke.models import Species, BaseStats, PokemonType, Move

# Raiz do projeto: Este arquivo está em src/nuzlocke/, então sobe 2 niveis.
# usar __file__ faz funcionar de qualquer pasta onde você rode o script.

CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "cache"

# Número do grupo de versões do Pokémon Emerald na PokeAPI.
EMERALD_GROUP = 6


def cached_get(kind: str, name: str) -> dict:
    """Busca um recuso na PokeAPI, guardando a resposta em disco.
    
    kind: "pokemon", "move", ou "type" (o mesmo nome usado na URL da API).
    Na primeira vez vai à internet: nas seguintes lê o arquivo local.
    """
    path = CACHE_DIR / kind / f"{name.lower()}.json"

    if path.exists():
        return json.loads(path.read_text())
    response = httpx.get(f"https://pokeapi.co/api/v2/{kind}/{name.lower()}")
    response.raise_for_status()         # se der erro (ex: 404), para ANTES de gravar
    data = response.json()

    path.parent.mkdir(parents=True, exist_ok=True)      # Cria a pasta se faltar
    path.write_text(json.dumps(data))
    return data


def fetch_species(name: str) -> Species:
    """Converte o JSON de um Pokémon da API em um objeto Species."""
    data = cached_get("pokemon", name)

    # A API manda uma lista de dicionários; extraímos só o nome de cada tipo.
    type_names = [entry["type"]["name"] for entry in data["types"]]

    # Os stats vêm como lista; viram um dicionário {nome: valor}.
    # O .replace troca "special-attack" por "special_attack" (nome do nosso campo)
    stats_by_name = {entry["stat"]["name"].replace("-", "_"): entry["base_stat"] for entry in data["stats"]}

    # Habilidades ocultas não existiam na Gen 3, então são filtradas
    abilities_by_name = [entry["ability"]["name"] for entry in data["abilities"] if not entry["is_hidden"]]

    return Species(
        id=data["id"],
        name=data["name"],
        types=type_names,
        base_stats=BaseStats(**stats_by_name),      # ** espalha o dicionário como argumentos
        abilities=abilities_by_name
    )

def fetch_type(name: str) -> dict:
    """Devolve o JSON bruto de um tipo (a escolha da geração é feita abaixo.)"""
    return cached_get("type", name)
    


def get_gen3_relations(data: dict) -> dict:
    """Escolhe as relações de dano do tipo que valiam na Gen 3.
    
    A API traz a tabela ATUAL e, em past_damage_relations, as versões antigas.
    Cada entrada antiga vale ATÉ a geração indicada. Queremos a de menor geração que
    seja >= 3; se não houver, vale a atual
    """
    best_gen = None
    best_relation = None
    for entry in data["past_damage_relations"]:
        # O número da geração está no fim da URL (.../generation/5/).
        gen = int(entry["generation"]["url"].rstrip("/").split("/")[-1])
        if gen >= 3 and(best_gen is None or gen < best_gen):
            best_gen = gen
            best_relation = entry["damage_relations"]

    if best_relation is not None:
        return best_relation
    return data["damage_relations"]

def build_type_chart() -> dict[PokemonType, dict[PokemonType, float]]:
    """Monta a tabela {atacante: {defensor: multiplicador}} dos 17 tipos.
    
    Só registra multiplicadores diferentes de 1.0; o que nã aparece vale 1.0
    Rode raramente: faz 17 requisições (depois de salvar, use o JSON)
    """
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
                    continue    # descarta tipos que não existem na Gen 3 (Fairy)
                chart[attacker][PokemonType(entry["name"])] = factor
    return chart


def get_group_id(entry: dict) -> int:
    """Extrai o número do grupo de versões de uma entrada de past_values"""
    url = entry["version_group"]["url"]
    return int(url.rstrip("/").split("/")[-1])

def apply_gen3_values(data: dict) -> dict:
    """Corrige poder, precisão, PP e tipo de um golpe para a época do Emerald.
    
    A API dá os valores ATUAIS. Cada entrada de past_values descreve como o golpe era
    ANTES do grupo indicado. Para o Emerald (grupo 6), valem as entradas com grupo MAIOR
    que 6, da mais antiga para a mais nova: o primeiro valor que não for None é o que o golpe
    tinha no Emerald. None significa "Não mudou".
    """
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
                    old_value = old_value["name"]   # tipo vem como {"name": ...}
                values[field] = old_value
                break       # achou o primeiro valor: passa para o próximo campo
    return values

def fetch_move(name: str) -> Move:
    """Converte o JSON de um golpe da API em um Move com valores da Gen 3."""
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
        # damage_class só serve aqui para saber se é golpe de status
        # A divisão fisico/especial vem do TIPO (regra da Gen 3)
        is_status=data["damage_class"]["name"] == "status"
    )
