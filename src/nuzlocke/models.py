from pydantic import BaseModel, Field, model_validator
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

class Nature(str, Enum):
    HARDY = "hardy"
    LONELY = "lonely"
    BRAVE = "brave"
    ADAMANT = "adamant"
    NAUGHTY = "naughty"
    BOLD = "bold"
    DOCILE = "docile"
    RELAXED = "relaxed"
    IMPISH = "impish"
    LAX = "lax"
    TIMID = "timid"
    HASTY = "hasty"
    SERIOUS = "serious"
    JOLLY = "jolly"
    NAIVE = "naive"
    MODEST = "modest"
    MILD = "mild"
    QUIET = "quiet"
    BASHFUL = "bashful"
    RASH = "rash"
    CALM = "calm"
    GENTLE = "gentle"
    SASSY = "sassy"
    CAREFUL = "careful"
    QUIRKY = "quirky"

class StatusCondition(str, Enum):
    BURN = "burn"
    FREEZE = "freeze"
    PARALYSIS = "paralysis"
    POISON = "poison"
    BADLY_POISON = "badly poisoned"
    SLEEP = "sleep"
class MoveCategory(str, Enum):
    PHYSICAL = "physical"
    SPECIAL = "special"
    STATUS = "status"

SPECIAL_TYPES = {
    PokemonType.FIRE,
    PokemonType.WATER,
    PokemonType.GRASS,
    PokemonType.ELECTRIC,
    PokemonType.PSYCHIC,
    PokemonType.ICE,
    PokemonType.DRAGON,
    PokemonType.DARK
}

def gen3_category(move_type: PokemonType, is_status:bool) -> MoveCategory:
    if is_status:
        return MoveCategory.STATUS
    if move_type in SPECIAL_TYPES:
        return MoveCategory.SPECIAL
    return MoveCategory.PHYSICAL
    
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
    critical_rate: int = Field(ge=0, le=4)
    is_status: bool = False

    @property
    def category(self) -> MoveCategory:
        return gen3_category(self.type, self.is_status)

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
    max_hp: int = Field(ge=1)
    ability: str
    moves: list[Move] = Field(max_length=4)
    status_condition: StatusCondition | None = None

    @model_validator(mode="after")
    def check_hp(self):
        if self.current_hp > self.max_hp:
            raise ValueError("current_hp cannot be greater than max_hp!")
        return self