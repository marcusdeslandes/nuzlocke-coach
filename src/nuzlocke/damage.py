from nuzlocke.models import BaseStats, Move, MoveCategory, PokemonType, StatusCondition
from nuzlocke.type_chart import TYPE_CHART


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

def damage_with_roll(
        level: int,
        move: Move,
        attacker_stats: BaseStats,
        defender_stats: BaseStats,
        attacker_types: list[PokemonType],
        defender_types: list[PokemonType],
        roll: int,
        attacker_status: StatusCondition | None = None,
) -> int:
    """Dano de um golpe com fator aleatório fixado em `roll` (85 a 100)."""

    if move.category == MoveCategory.STATUS or move.power is None:
        return 0
    attack, defense = select_stats(move, attacker_stats, defender_stats)
    damage = base_damage(level, move.power, attack, defense)
    if attacker_status == StatusCondition.BURN and move.category == MoveCategory.PHYSICAL:
        damage = damage // 2
    damage = damage + 2

    if stab_multiplier(move.type, attacker_types) == 1.5:
        damage = damage * 15 // 10

    for defender_type in defender_types:
        factor = TYPE_CHART[move.type].get(defender_type, 1.0)
        damage = int(damage * factor)
    return damage * roll // 100

def calculate_damage(
        level: int,
        move: Move,
        attacker_stats: BaseStats,
        defender_stats: BaseStats,
        attacker_types: list[PokemonType],
        defender_types: list[PokemonType],
        attacker_status: StatusCondition | None = None,
) -> tuple[int, int]:
    """Devolve (dano mínimo, dano máximo) de um golpe"""
    low = damage_with_roll(level, move, attacker_stats, defender_stats, attacker_types, defender_types, roll=85, attacker_status=attacker_status,)
    high = damage_with_roll(level, move, attacker_stats, defender_stats, attacker_types, defender_types, roll=100, attacker_status=attacker_status,)
    return (low, high)