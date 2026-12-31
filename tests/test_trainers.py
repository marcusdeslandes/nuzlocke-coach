from nuzlocke.models import PokemonType, TrainerRole
from nuzlocke.trainers import build_pokemon, load_trainers


def test_trainers_are_loaded():
    trainers = load_trainers()
    assert len(trainers) >= 1

def test_all_parties_are_not_empty():
    for trainer in load_trainers():
        assert len(trainer.party) >= 1

def test_roxanne_has_expected_party():
    # Fonte: Bulbapedia, Roxanne, seção Pokemon Emerald
    roxanne = {t.name: t for t in load_trainers()}["Roxanne"]
    assert roxanne.badge == 1
    assert [p.level for p in roxanne.party] == [12, 12, 15]

def test_all_species_and_moves_exist():
    # Usa a rede na primeira execução: depois lê do cache.
    from nuzlocke.pokeapi import fetch_move, fetch_species

    for trainer in load_trainers():
        for pokemon in trainer.party:
            fetch_species(pokemon.species)      # 404 se o nome estive errado
            for move in pokemon.moves:
                fetch_move(move)

def test_build_roxannes_geodude():
    geodude = load_trainers()[0].party[0]
    pokemon = build_pokemon(geodude)
    assert pokemon.level == 12
    assert pokemon.current_hp == pokemon.max_hp
    assert pokemon.stats.hp == pokemon.max_hp
    assert len(pokemon.moves) == 4
    assert pokemon.stats.hp == 35

def test_geodude_types():
    pokemon = build_pokemon(load_trainers()[0].party[0])
    assert PokemonType.ROCK in pokemon.species.types
    assert PokemonType.GROUND in pokemon.species.types

def test_brawly_has_expected_party():
    # Fonte: Bulbapedia, Brawly, seção Pokemon Emerald
    brawly = {t.name: t for t in load_trainers()}["Brawly"]
    assert brawly.badge == 2
    assert [p.level for p in brawly.party] == [16, 16, 19]

def test_trainer_name_are_unique():
    names = [t.name for t in load_trainers()]
    assert len(names) == len(set(names))

def test_gym_badges_are_unique():
    badges = [t.badge for t in load_trainers() if t.role == TrainerRole.GYM_LEADER]
    assert len(badges) == len(set(badges))

def test_wattson_has_expected_party():
    # Fonte: Bulbapedia, Wattson, seção Pokémon Emerald
    wattson = {t.name: t for t in load_trainers()}["Wattson"]
    assert wattson.badge == 3
    assert wattson.location == "Mauville City"
    assert [p.species for p in wattson.party] == ["voltorb", "electrike", "magneton", "manectric"]
    assert [p.level for p in wattson.party] == [20, 20, 22, 24]

def test_wattsons_magneton_is_electric_steel():
    wattson = {t.name: t for t in load_trainers()}["Wattson"]
    magneton = build_pokemon(wattson.party[2])
    assert set(magneton.species.types) == {PokemonType.ELECTRIC, PokemonType.STEEL}