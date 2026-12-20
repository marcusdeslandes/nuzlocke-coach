from nuzlocke.models import Nature

NATURE_EFFECTS = {
    #attack
    Nature.HARDY: None,
    Nature.LONELY: ("attack", "defense"),
    Nature.BRAVE: ("attack", "speed"),
    Nature.ADAMANT: ("attack", "special_attack"),
    Nature.NAUGHTY: ("attack", "special_defense"),
    #defense
    Nature.BOLD: ("defense", "attack"),
    Nature.DOCILE: None,
    Nature.RELAXED: ("defense", "speed"),
    Nature.IMPISH: ("defense", "special_attack"),
    Nature.LAX: ("defense", "special_defense"),
    #speed
    Nature.TIMID: ("speed", "attack"),
    Nature.HASTY: ("speed", "defense"),
    Nature.SERIOUS: None,
    Nature.JOLLY: ("speed", "special_attack"),
    Nature.NAIVE: ("speed", "special_defense"),
    #Especial Attack
    Nature.MODEST: ("special_attack", "attack"),
    Nature.MILD: ("special_attack", "defense"),
    Nature.QUIET: ("special_attack", "speed"),
    Nature.BASHFUL: None,
    Nature.RASH: ("special_attack", "special_defense"),
    #Especial Defense
    Nature.CALM: ("special_defense", "attack"),
    Nature.GENTLE: ("special_defense", "defense"),
    Nature.SASSY: ("special_defense", "speed"),
    Nature.CAREFUL: ("special_defense", "special_attack"),
    Nature.QUIRKY: None
}

def nature_modifier(nature: Nature, stat: str) -> float:
    effect = NATURE_EFFECTS[nature]
    if effect is None:
        return 1.0
    up, down = effect
    if stat == up:
        return 1.1
    if stat == down:
        return 0.9
    return 1.0

def calculate_hp(base: int, iv: int, ev: int, level: int) -> int:
    core = 2 * base + iv + ev // 4
    return core * level // 100 + level + 10

def calculate_stat(base: int, iv: int, ev: int, level: int, modifier: float) -> int:
    core = 2 * base + iv + ev // 4
    raw = core * level // 100 + 5
    return int(raw * modifier)