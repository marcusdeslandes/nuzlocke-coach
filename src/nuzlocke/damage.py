from nuzlocke.models import PokemonType


def stab_multiplier(move_type: PokemonType, attacker_types: list[PokemonType]) -> float:
    """Devolve 1.5 se o tipo do golpe é um dos tipos do atacante, senão 1.0"""
    if move_type in attacker_types:
        return 1.5
    return 1.0