import math

from pydantic import BaseModel

from nuzlocke.damage import calculate_damage
from nuzlocke.models import BaseStats, FirstMove, Move, Pokemon
from nuzlocke.type_chart import type_multiplier

# Golpes que derrotam quem os usa: a IA nao os repete turno após turno.
SELF_KO_MOVES = {"self-destruct", "explosion"}


def hits_to_ko(damage_range: tuple[int, int], target_hp: int) -> tuple[int, int | None] | None:
    """Devolve (mínimo de golpes, máximo de golpes) para derrubar o alvo.
    
    O mínimo usa o dano máximo, o máximo usa o dano mínimo.
    Devolve None se o golpe não causa dano.
    """
    min_damage, max_damage = damage_range

    if max_damage == 0:
        return None
    
    min_hits = math.ceil(target_hp / max_damage)
    if min_damage == 0:
        return min_hits, None
    max_hits = math.ceil(target_hp / min_damage)
    return min_hits, max_hits

def compare_speed(attacker_stats: BaseStats, defender_stats: BaseStats) -> FirstMove:
    """Quem age primeiro, comparando speed real (sem prioridade nem paralisia)."""
    if attacker_stats.speed > defender_stats.speed:
        return FirstMove.ATTACKER
    if defender_stats.speed > attacker_stats.speed:
        return FirstMove.DEFENDER
    return FirstMove.TIE

class MoveOutcome(BaseModel):
    move: str
    damage_min: int
    damage_max: int
    hits_to_ko_min: int | None
    hits_to_ko_max: int | None
    type_multiplier: float

class MatchupSummary(BaseModel):
    first_move: FirstMove
    attacker_outcome: MoveOutcome
    defender_outcome: MoveOutcome

def evaluate_move(attacker: Pokemon, move: Move, defender: Pokemon) -> MoveOutcome:
    if attacker.stats is None or defender.stats is None:
        raise ValueError("Both Pokemon need real stats")
 
    damage_min, damage_max = calculate_damage(attacker.level, move, attacker.stats, defender.stats, attacker.species.types, defender.species.types, attacker.status_condition)
    
    hits = hits_to_ko((damage_min, damage_max), defender.current_hp)
    if hits is None:
        hits_min, hits_max = None, None
    else:
        hits_min, hits_max = hits

    multiplier = type_multiplier(move.type, defender.species.types)

    return MoveOutcome(
        move=move.name,
        damage_min=damage_min,
        damage_max=damage_max,
        hits_to_ko_min=hits_min,
        hits_to_ko_max=hits_max,
        type_multiplier=multiplier,
    )

def pick_enemy_move(attacker: Pokemon, defender: Pokemon) -> Move:
    """Escolhe o golpe do inimigo: o de maior dano máximo, sem golpes suicidas."""
    if attacker.stats is None or defender.stats is None:
        raise ValueError("Both Pokemon need real stats")

    # Se o Pokémon só tiver golpes suicidas, a lista filtrada fica vazia
    # e o "or" devolve todos os golpes
    candidates = [m for m in attacker.moves if m.name not in SELF_KO_MOVES] or attacker.moves

    return max(
        candidates,
        key=lambda m: calculate_damage(
            attacker.level, m, attacker.stats, defender.stats,
            attacker.species.types, defender.species.types,
            attacker.status_condition,
        )[1],
    )

def summarize_matchup(
        attacker: Pokemon, attacker_move: Move,
        defender: Pokemon, defender_move: Move
) -> MatchupSummary:
    """Resumo de uma luta: quem age primeiro e o resultado de cada golpe."""

    if attacker.stats is None or defender.stats is None:
        raise ValueError("Both Pokemon need real stats")

    first_move = compare_speed(attacker.stats, defender.stats)
    attacker_outcome = evaluate_move(attacker, attacker_move, defender)
    defender_outcome = evaluate_move(defender, defender_move, attacker)

    return MatchupSummary(
        first_move=first_move, 
        attacker_outcome=attacker_outcome, 
        defender_outcome=defender_outcome,
    )