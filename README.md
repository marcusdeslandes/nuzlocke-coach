# Nuzlocke Coach

An AI agent that guides you step by step through **Pokémon Emerald Nuzlocke** runs, giving tips based on your progress.

> **Status:** work in progress. The data layer (models, species, type chart, moves) is being built first. The agent and emulator integration come later.

## Why this project?

Nuzlocke runs are decided by small details: type matchups, level caps, critical hits, a gym leader's exact team. This project aims to give an LLM agent **reliable game data and the Nuzlocke rules**, so its advice is grounded in facts instead of memory.

## Design principle: Gen 3 accuracy

Pokémon Emerald is a Gen 3 game, but public APIs return the **modern** data. This project corrects that on purpose:

- **Type chart:** built from PokeAPI's `past_damage_relations`, using the oldest entry that still applies to Gen 3. Fairy is discarded (it does not exist in Gen 3), and Gen 3 quirks are preserved (for example, Ghost and Dark deal half damage to Steel).
- **Abilities:** hidden abilities are filtered out (they did not exist in Gen 3).
- **Moves (planned):** power, accuracy and PP corrected through `past_values`, and the physical/special split derived from the move **type**, as in Gen 3.

## Assumptions about trainer Pokémon

Trainer data (species, levels, moves, held items) comes from Bulbapedia. The hidden
values that determine a trainer Pokémon's real stats are **assumptions**, not verified data:

- **IVs:** 31 in every stat
- **EVs:** 0 in every stat
- **Nature:** neutral (Hardy)
- **Ability:** the first non-hidden ability of the species

These defaults keep the calculations reproducible. The actual game may use different
values, so enemy stats can differ by a few points from what this project computes.
Damage estimates should be read as approximations, not exact predictions.

Verifying the real values against the pret/pokeemerald decompilation
(`src/data/trainers.h`) is listed in the roadmap.

## What works today

- Validated data models with Pydantic: `Move`, `Species`, `BaseStats`, `Pokemon`, plus enums for types and status conditions.
- `fetch_species(name)`: builds a `Species` from PokeAPI.
- `build_type_chart()`: generates the Gen 3 type effectiveness table for all 17 types.
- `data/type_chart_gen3.json`: the generated table, so the project does not need the internet to compute matchups.
- `type_multiplier(move_type, defender_types)`: returns `0`, `0.25`, `0.5`, `1`, `2` or `4`.
- `fetch_move(name)`: builds a `Move` from PokeAPI (Gen 3 corrections in progress).
- Gen 3 damage calculation (min/max range), validated against a Gen 3 damage calculator:
    STAB, type effectiveness, physical/special split by type, burn.
- hits_to_ko, compare_speed and summarize_matchup added.

## Not yet considered in damage
- Critical hits and stat stages
- Weather, screens (Reflect/Light Screen), held items
- Abilities (Guts, Flash Fire, Levitate, Wonder Guard...)
- Double battles
- Fixed-damage moves (Seismic Toss, Dragon Rage, Night Shade)

## Project structure

```
nuzlocke-coach/
├── data/
│   └── type_chart_gen3.json     # generated Gen 3 type chart
├── src/
│   └── nuzlocke/
│       ├── models.py            # Pydantic models and enums
│       ├── pokeapi.py           # PokeAPI client and Gen 3 data helpers
│       └── type_chart.py        # loads the chart, computes multipliers
├── try_*.py                     # scratch scripts for manual experiments
└── README.md
```

## Getting started

Requires Python 3.12 or newer.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS
pip install httpx pydantic
pip install -e .
pytest
```

Run the experiment scripts from the project root:

```
python try_types.py
```

To regenerate the type chart from PokeAPI (makes 17 requests, so please do it sparingly):

```python
from nuzlocke.pokeapi import build_type_chart
# then save the result with save_type_chart(...)
```

## Roadmap

- [x] Core data models
- [x] Species from PokeAPI
- [x] Gen 3 type chart and effectiveness calculator
- [x] Moves from PokeAPI
- [x] Gen 3 move corrections (`past_values`) and physical/special split by type
- [x] Local cache for API data
- [ ] Verify trainer IVs, nature and ability against pokeemerald
- [ ] Gym leader, rival and Elite Four teams for Emerald
- [ ] Nuzlocke rules engine (first encounter per route, permadeath, level caps)
- [ ] Damage and risk estimation, including critical hit rates
- [ ] LLM agent with tool use
- [ ] Reading game state from the mGBA emulator (Lua scripting)
- [ ] Interface and run dashboard
- [ ] Automated tests with pytest

## ROMs and legal

This repository does **not** include ROMs or save files, and never will. To use the emulator integration you must provide your own legally obtained copy of the game.

Pokémon is a trademark of Nintendo, Game Freak and Creatures Inc. This is a fan project and is not affiliated with them.

## Data source

Game data comes from [PokeAPI](https://pokeapi.co/), a free service. Please be considerate with request volume.
