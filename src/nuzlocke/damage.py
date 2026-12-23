from nuzlocke.models import BaseStats, Move, MoveCategory, PokemonType


def stab_multiplier(move_type: PokemonType, attacker_types: list[PokemonType]) -> float:
    """Devolve 1.5 se o tipo do golpe é um dos tipos do atacante, senão 1.0"""
    if move_type in attacker_types:
        return 1.5
    return 1.0

def select_stats(move: Move, attacker_stats: BaseStats, defender_stats: BaseStats) -> tuple [int, int]:
    """Devolve (ataque, defesa) conforme a categoria do golpe (regra da Gen 3)."""
    if move.category == MoveCategory.STATUS:
        raise ValueError("status moves do not deal damage.")
    if move.category == MoveCategory.SPECIAL:
        return attacker_stats.special_attack, defender_stats.special_defense
    return attacker_stats.attack, defender_stats.defense

def base_damage(level: int, power: int, attack: int, defense: int) -> int:
    """Primeira parte da fórmula de dano da Gen 3, antes de burn, +2, STAB etc.
    Todas as divisões são inteiras(//) como no jogo."""
    damage = ((2 * level // 5 + 2) * power * attack // defense) // 50
    return damage