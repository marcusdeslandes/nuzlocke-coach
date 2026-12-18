from pydantic import BaseModel, Field
from enum import Enum

class PokemonType(str, Enum):
    NORMAL = "normal"
    FIGHTING = "fighting"
    FLYING = "flying"
    POISON = "poison"
    GROUND = "ground"
    ROCK = "rock"
    BUG = "bug"
    GHOST = "ghost"
    STEEL = "steel"
    FIRE = "fire"
    WATER = "water"
    GRASS = "grass"
    ELECTRIC = "electric"
    PSYCHIC = "psychic"
    ICE = "ice"
    DRAGON = "dragon"
    DARK = "dark"

class StatusCondition(str, Enum):
    BURN = "burn"
    FREEZE = "freeze"
    PARALYSIS = "paralysis"
    POISON = "poison"
    BADLY_POISON = "badly poisoned"
    SLEEP = "sleep"

class BaseStats(BaseModel):
    hp: int
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    speed: int

    @property
    def total(self) -> int:
        return(
            self.hp +
            self.attack +
            self.defense +
            self.special_attack +
            self.special_defense +
            self.speed
        )

class Move(BaseModel):
    name: str
    type: PokemonType
    power: int | None = Field(default=None, ge=0)
    accuracy: int | None = Field(default=None, ge=0, le=100)
    pp: int = Field(ge=0)
    critical_rate: int

class Species(BaseModel):
    id: int
    name: str
    types: list[PokemonType]
    base_stats: BaseStats
    abilities: list[str]

class Pokemon(BaseModel):
    species: Species
    nickname: str | None = None
    level: int = Field(ge=1, le=100)
    current_hp: int = Field(ge=0)
    max_hp: int = Field(ge=0)
    ability: str
    moves: list[Move] = Field(max_length=4)
    status_condition: StatusCondition | None

