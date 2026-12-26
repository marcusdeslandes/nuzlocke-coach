from nuzlocke.trainers import load_trainers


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