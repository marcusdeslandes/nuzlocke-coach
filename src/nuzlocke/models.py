from enum import Enum

from pydantic import BaseModel, Field, model_validator


# ----------------------------------------------------------------------------
# ENUMS: conjuntos fechados de valores. O Pyandic recusa qualquer valor que
# não esteja na lista (ex: "agua" é rejeitado, só "water" passa).
# Os valores são em inglês porque são iguais aos que a PokeAPI devolve.
class PokemonType(str, Enum):
    """Os 17 tipos da Gen 3 (Nâo existe Fairy)"""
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
    """Condições que ficam salavs no Pokemon, mesmo fora da batalha.
    As voláteis (confusão, flinch...) só existem em batalha e ficam de fora"""
    BURN = "burn"
    FREEZE = "freeze"
    PARALYSIS = "paralysis"
    POISON = "poison"
    BADLY_POISON = "badly poisoned"
    SLEEP = "sleep"
class MoveCategory(str, Enum):
    PHYSICAL = "physical" # usa Attack e Defense
    SPECIAL = "special" # usa Sp. Attack e Sp. Defense
    STATUS = "status" # não causa dano
class Nature(str, Enum):
    """As 25 naturezas. Cada uma (menos 5 neutras) sobe um stat 10% e desce outro"""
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

# Na Gen 3, a categoria fisica/especial depende só do TIPO do golpe.
# (Nos jogos modernos depende do golpe, por isso nã usamos o dado da API)
SPECIAL_TYPES = {
    PokemonType.FIRE,
    PokemonType.WATER,
    PokemonType.GRASS,
    PokemonType.ELECTRIC,
    PokemonType.PSYCHIC,
    PokemonType.ICE,
    PokemonType.DRAGON,
    PokemonType.DARK
    # ... (Os 8 tipos especiais)
}

def gen3_category(move_type: PokemonType, is_status:bool) -> MoveCategory:
    """Devolve a categoria do golpe pelas regras da Gen #"""
    if is_status:                       # golpes como Growl não causam dano
        return MoveCategory.STATUS
    if move_type in SPECIAL_TYPES:      # tipo especial -> golpe especial
        return MoveCategory.SPECIAL
    return MoveCategory.PHYSICAL        # todo o resto é fisico
    
class BaseStats(BaseModel):
    """Os 6 stats base de uma ESPÉCIE (iguais para todo Mudkip do mundo)"""
    hp: int
    attack: int
    defense: int
    special_attack: int
    special_defense: int
    speed: int

    @property
    def total(self) -> int:
        # Calculado na hora (e não guardado) para nunca ficar desuatalizado.
        # Usa-se assim: stats.total (sem parenteses)
        return(
            self.hp +
            self.attack +
            self.defense +
            self.special_attack +
            self.special_defense +
            self.speed
        )

class Move(BaseModel):
    """Um golpe, ja´com os valores da Gen 3"""
    name: str
    type: PokemonType
    # power/accuracy podem ser None: Growl não tem poder, Swift nunca erra.
    power: int | None = Field(default=None, ge=0)
    accuracy: int | None = Field(default=None, ge=0, le=100)
    pp: int = Field(ge=0)
    # Estágio de Crítico (0 a 4), não uma porcentagem.
    # Gen 3: 0 = 1/16, 1 = 1/8, 2 = 1/4, 3 = 1/3, 4 = 1/2
    critical_rate: int = Field(ge=0, le=4)
    # Guardamos só se é golpe de status; a categoria é CALCULADA abaixo.
    is_status: bool = False

    @property
    def category(self) -> MoveCategory:
        return gen3_category(self.type, self.is_status)

class Species(BaseModel):
    """Dados de uma espécie (o que a PokeAPI fornece)"""
    id: int
    name: str
    types: list[PokemonType]        # 1 ou 2 tipos
    base_stats: BaseStats
    abilities: list[str]            # só as não ocultas (ocultas não existiam na Gen 3)

class Pokemon(BaseModel):
    """O SEU Pokémon: uma espécie + os dados individuais (nível, HP, golpes ...)"""
    species: Species
    nickname: str | None = None
    level: int = Field(ge=1, le=100)
    current_hp: int = Field(ge=0)       # 0 = desmaiado (em Nuzlocke, morto)
    max_hp: int = Field(ge=1)
    ability: str
    moves: list[Move] = Field(max_length=4)
    status_condition: StatusCondition | None = None
    stats: BaseStats | None = None

    @model_validator(mode="after")
    def check_hp(self):
        # Field valida Um campo por vez. Esta regra envolve DOIS campos,
        # então precisa de um validador do modelo inteiro.
        if self.current_hp > self.max_hp:
            raise ValueError("current_hp cannot be greater than max_hp!")
        return self     # obrigatório: devolver o próprio objeto

class IVs(BaseModel):
    hp: int = Field(ge=0, le=31)
    attack: int = Field(ge=0, le=31)
    defense: int = Field(ge=0, le=31)
    special_attack: int = Field(ge=0, le=31)
    special_defense: int = Field(ge=0, le=31)
    speed: int = Field(ge=0, le=31)

class EVs(BaseModel):
    hp: int = Field(default=0, ge=0, le=255)
    attack: int = Field(default=0, ge=0, le=255)
    defense: int = Field(default=0, ge=0, le=255)
    special_attack: int = Field(default=0, ge=0, le=255)
    special_defense: int = Field(default=0, ge=0, le=255)
    speed: int = Field(default=0, ge=0, le=255)

    @model_validator(mode="after")
    def check_total(self):
        total = (self.hp + self.attack + self.defense + self.special_attack + self.special_defense + self.speed)
        if total > 510:
            raise ValueError(f"Total EVs ({total}) cannot be greater than 510")
        return self

class TrainerRole(str, Enum):
    GYM_LEADER = "gym_leader"
    RIVAL = "rival"
    ELITE_FOUR = "elite_four"
    CHAMPION = "champion"

class BattleType(str, Enum):
    SINGLE = "single" 
    DOUBLE = "double"
class TrainerPokemon(BaseModel):
    species: str
    level: int = Field(ge=1, le=100)
    moves: list[str] = Field(max_length=4)
    held_item: str | None = None

class Trainer(BaseModel):
    name: str
    role: TrainerRole
    location: str
    badge: int | None = Field(default=None, ge=1, le=8)
    battle_type: BattleType
    party: list[TrainerPokemon]

class FirstMove(str, Enum):
    ATTACKER = "attacker"
    DEFENDER = "defender"
    TIE = "tie"