import math

from nuzlocke.models import BaseStats, FirstMove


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