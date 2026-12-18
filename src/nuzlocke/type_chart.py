from nuzlocke.models import PokemonType

TYPE_CHART = {
    PokemonType.WATER: {
        PokemonType.FIRE: 2.0,
        PokemonType.ROCK: 2.0,
        PokemonType.GROUND: 2.0,
        PokemonType.GRASS: 0.5,
        PokemonType.WATER: 0.5,
        PokemonType.DRAGON: 0.5
    },
    PokemonType.FIRE: {
        PokemonType.BUG: 2.0,
        PokemonType.GRASS: 2.0,
        PokemonType.ICE: 2.0,
        PokemonType.STEEL: 2.0,
        PokemonType.DRAGON: 0.5,
        PokemonType.FIRE: 0.5,
        PokemonType.ROCK: 0.5,
        PokemonType.WATER: 0.5,
    },
    PokemonType.GRASS: {
        PokemonType.WATER: 2.0,
        PokemonType.GROUND: 2.0,
        PokemonType.ROCK: 2.0,
        PokemonType.FIRE: 0.5,
        PokemonType.GRASS: 0.5,
        PokemonType.POISON: 0.5,
        PokemonType.FLYING: 0.5,
        PokemonType.BUG: 0.5,
        PokemonType.DRAGON: 0.5,
        PokemonType.STEEL: 0.5
    }
}

def type_multiplier(move_type: PokemonType, defender_types: list[PokemonType]) -> float:
    result = 1.0
    for defender_type in defender_types:
        result *= TYPE_CHART[move_type].get(defender_type, 1.0)
    return result