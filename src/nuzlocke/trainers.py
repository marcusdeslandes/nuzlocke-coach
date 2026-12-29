import json
from pathlib import Path

from nuzlocke.models import (
    EVs,
    IVs,
    Nature,
    Pokemon,
    Trainer,
    TrainerPokemon,
)
from nuzlocke.pokeapi import fetch_move, fetch_species
from nuzlocke.stats import calculate_all_stats

# Suposições sobre os Pokemon de treinadores (ver README).
TRAINER_IVS = IVs(
    hp=31, attack=31, defense=31, special_attack=31, special_defense=31, speed=31
)
TRAINER_EVS = EVs()
TRAINER_NATURE = Nature.HARDY 

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "trainers_emerald.json"

def load_trainers() -> list[Trainer]:
    """Lê o JSON e valida cada treinador com o Pydantic."""
    with open(DATA_PATH) as f:
        raw = json.load(f)
    return [Trainer(**item) for item in raw]

def build_pokemon(trainer_pokemon: TrainerPokemon) -> Pokemon:
    """Monta um pokemon completo a partir dos dados de um treinador."""
    species = fetch_species(trainer_pokemon.species)
    moves = [fetch_move(name) for name in trainer_pokemon.moves]
    stats = calculate_all_stats(species.base_stats, TRAINER_IVS, TRAINER_EVS, trainer_pokemon.level, TRAINER_NATURE)
    return Pokemon(
        species=species,
        level = trainer_pokemon.level,
        moves=moves,
        current_hp=stats.hp,
        max_hp=stats.hp,
        ability=species.abilities[0],
        stats=stats
    )