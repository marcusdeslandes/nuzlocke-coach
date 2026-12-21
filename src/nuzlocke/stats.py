from nuzlocke.models import Nature, BaseStats, IVs, EVs

# Para cada natureza: (stat que sobe 10%, stat que desce 10%), ou None se neutra.
# Os nomes dos stats são os mesmos campos do BaseStats. O HP nunca é afetado.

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
    """Devolve 1.1 se a natureza sobe este stat, 0.9 se desce, 1.0 se não afeta."""
    effect = NATURE_EFFECTS[nature]
    if effect is None:      # tratar o None ANTES de desempacotar a tupla
        return 1.0
    up, down = effect       # desempacota ("attack", "defense") em duas variáveis
    if stat == up:
        return 1.1
    if stat == down:
        return 0.9
    return 1.0

def calculate_hp(base: int, iv: int, ev: int, level: int) -> int:
    """HP real na Gen 3.
    
    Um valor central (2 x base + IV + EV/4) é escalado pelo nível e somado a nível + 10.
    Toda as divisões são INTEIRAS (//), como no jogo.
    """
    core = 2 * base + iv + ev // 4
    return core * level // 100 + level + 10

def calculate_stat(base: int, iv: int, ev: int, level: int, modifier: float) -> int:
    """Attack, Defense, Sp. Attack, Sp. Defense ou Speed reais na Gen 3.
    
    Mesmo valor central do HP, escalado pelo nível, mais 5. A natureza multiplica por 
    ÚLTIMO e o resultado é trucnado (int), nunca arredondado.
    """
    core = 2 * base + iv + ev // 4
    raw = core * level // 100 + 5
    return int(raw * modifier)

def calculate_all_stats(base_stats: BaseStats, ivs: IVs, evs: EVs, level: int, nature: Nature) -> BaseStats:
    hp = calculate_hp(base_stats.hp, ivs.hp, evs.hp, level)
    attack = calculate_stat(base_stats.attack, ivs.attack, evs.attack, level, nature_modifier(nature, "attack"))
    defense = calculate_stat(base_stats.defense, ivs.defense, evs.defense, level, nature_modifier(nature, "defense"))
    special_attack = calculate_stat(base_stats.special_attack, ivs.special_attack, evs.special_attack, level, nature_modifier(nature, "special_attack"))
    special_defense = calculate_stat(base_stats.special_defense, ivs.special_defense, evs.special_defense, level, nature_modifier(nature, "special_defense"))
    speed = calculate_stat(base_stats.speed, ivs.speed, evs.speed, level, nature_modifier(nature, "speed"))

    real_stats = BaseStats(
         hp = hp, 
         attack = attack, 
         defense = defense, 
         special_attack = special_attack, 
         special_defense = special_defense, 
         speed = speed)
    return real_stats
