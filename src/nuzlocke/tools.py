import httpx
from pydantic import ValidationError

from nuzlocke.damage import calculate_damage
from nuzlocke.matchup import summarize_matchup
from nuzlocke.trainers import TrainerPokemon, build_pokemon, load_trainers


def _find_trainer(name: str):
    """Procura um treinador pelo nome sem diferenciar maiúsculas"""
    for trainer in load_trainers():
        if trainer.name.lower() == name.lower():
            return trainer
    return None

def _trainer_not_found(name: str) -> dict:
    return {
        "error": f"trainer '{name}' not found",
        "available": [t.name for t in load_trainers()]
    }

def get_trainer(name: str) -> dict:
    """Devolve o time de um treinador pelo nome."""
    trainer = _find_trainer(name)
    if trainer is None:
        return _trainer_not_found(name)
    return trainer.model_dump(mode="json")

def list_trainers() -> dict:
    """Lista os treinadores disponíveis, com função, local e insígnia."""
    result = []
    for trainer in load_trainers():
        result.append({
            "name": trainer.name,
            "role": trainer.role.value,
            "location": trainer.location,
            "badge": trainer.badge,
            "party_size": len(trainer.party)
        })
    return {"trainers": result}


def matchup(trainer: str, slot: int, species: str, level: int, move: str) -> dict:
    """Resumo da luta entre o seu pokemon e um pokemon do treinador."""
    trainer_data = _find_trainer(trainer)
    if trainer_data is None:
        return _trainer_not_found(trainer)

    if not 1 <= slot <= len(trainer_data.party):
        return {
            "error": f"slot {slot} is out of range",
            "valid_slots": f"1 to {len(trainer_data.party)}"
        }

    try:
        enemy = build_pokemon(trainer_data.party[slot -1])
        mine = build_pokemon(
            TrainerPokemon(species=species, level=level, moves=[move])
        )
    except httpx.HTTPStatusError:
        return{"error": f"species '{species}' or move '{move}' not found in PokeAPI"}
    except ValidationError as exc:
        return {"error": f"invalid input: {exc.errors()[0]['msg']}"}

    enemy_move = max(
        enemy.moves,
        key=lambda m: calculate_damage(
            enemy.level, m, enemy.stats, mine.stats, enemy.species.types, mine.species.types,
        )[1],
    )

    summary = summarize_matchup(mine, mine.moves[0], enemy, enemy_move)

    result = summary.model_dump(mode="json")
    result["assumptions"] = (
        "Your pokemon is assumed to have IVs 31, Evs 0 and a neutral nature; "
        "the enemy uses the move with the highest max damage against you."
    )

    return result
