# Nuzlocke Coach

An AI agent that guides you step by step through **Pokémon Emerald Nuzlocke** runs, giving tips based on your progress. It runs in the terminal today, on a free LLM tier.

> **Status:** work in progress. The data layer, the Gen 3 battle math and the agent loop are done. More trainers, a web interface, the Nuzlocke rules engine and the emulator integration come next.

## Why this project?

Nuzlocke runs are decided by small details: type matchups, level caps, critical hits, a gym leader's exact team. This project gives an LLM agent **reliable game data and calculations**, so its advice is grounded in facts instead of memory.

**Design principle:** the LLM never calculates or "remembers" game data. It only chooses which tool to call and explains the result in plain language. Everything else is ordinary, tested Python.

## Example

A real session (output shortened):

```
you> Qual o time da Roxanne?
coach> Roxanne tem três Pokémon: dois Geodude nível 12 (tackle, defense-curl,
rock-throw, rock-tomb) e um Nosepass nível 15 (block, harden, tackle, rock-tomb),
segurando uma Oran Berry.

you> Meu mudkip nivel 12 com Water Gun contra o primeiro pokemon dela?
coach> O Water Gun causa de 40 a 48 de dano (multiplicador de tipo 4x), o que
derruba o Geodude em 1 golpe. Seu Mudkip age primeiro, então vence de primeira.
(Assumimos IVs 31, EVs 0 e natureza neutra.)

you> e se eu usar Tackle?
coach> O Tackle causa só 1 a 2 de dano e precisaria de 18 a 35 golpes, enquanto
o Rock Throw do Geodude derruba seu Mudkip em 3 a 4 golpes. Com Tackle você não vence.

you> Quantos pokemons o brawly tem?
coach> Só há dados da Roxanne no banco de dados; o Brawly ainda não está disponível.
```

The agent refuses to invent data it does not have, and every number above comes from a tool, not from the model.

## How it works

```
 you ──► chat.py ──► agent.py ──► LLM (free tier, OpenAI-compatible API)
                        │              │
                        │   asks for a tool (get_trainer, matchup)
                        ▼              │
                    run_tool ◄─────────┘
                        │
                        ▼
                    tools.py ──► trainers, damage, stats, type chart (plain Python)
```

1. Your question and a system prompt go to the LLM, together with the description of each tool.
2. If the model asks for a tool, `run_tool` executes the matching Python function and sends the result back.
3. The loop repeats (up to a step limit) until the model answers in text.

Tools return readable errors (for example, the list of available trainers) instead of raising exceptions, so the model can correct a bad call by itself.

## Gen 3 accuracy

Pokémon Emerald is a Gen 3 game, but public APIs return the **modern** data. This project corrects that on purpose:

- **Type chart:** built from PokeAPI's `past_damage_relations`, using the oldest entry that still applies to Gen 3. Fairy is discarded (it does not exist in Gen 3), and Gen 3 quirks are preserved (for example, Ghost and Dark deal half damage to Steel).
- **Abilities:** hidden abilities are filtered out (they did not exist in Gen 3).
- **Moves:** power, accuracy, PP and type are corrected through `past_values` (for example, Tackle has power 35 and accuracy 95 in Emerald).
- **Physical/special split:** decided by the move **type**, as in Gen 3 (Bite is a Dark move, so it is special). PokeAPI's `damage_class` is only used to tell status moves apart.

## What works today

- Validated data models with Pydantic: `Move`, `Species`, `BaseStats`, `Pokemon`, `IVs`, `EVs`, `Trainer`, plus enums for types, natures, status conditions and more.
- **PokeAPI client** with a local cache (`data/cache/`, not versioned), so each resource is downloaded only once.
- **Type chart** for all 17 Gen 3 types, generated once and saved to `data/type_chart_gen3.json`. Matchups are computed without the internet.
- **Stat calculation:** real HP and stats from base stats, level, IVs, EVs and all 25 natures.
- **Damage calculation** returning the minimum and maximum damage: STAB, type effectiveness (one type at a time, as the game truncates between them), physical/special split, burn. Validated against a Gen 3 damage calculator.
- **Matchup helpers:** hits needed to KO, who moves first (Speed), and a full matchup summary.
- **Trainer data** for Emerald (all the gym leaders without elite four and champion), loaded and validated from `data/trainers_emerald.json`.
- **LLM agent** with tool use in the terminal, with two tools: `get_trainer` and `matchup`.
- Automated tests with `pytest`.

## Project structure

```
nuzlocke-coach/
├── chat.py                      # terminal chat
├── data/
│   ├── type_chart_gen3.json     # generated Gen 3 type chart
│   └── trainers_emerald.json    # trainer teams (source: Bulbapedia)
├── src/
│   └── nuzlocke/
│       ├── models.py            # Pydantic models and enums
│       ├── pokeapi.py           # PokeAPI client, cache and Gen 3 corrections
│       ├── type_chart.py        # loads the chart, computes type multipliers
│       ├── stats.py             # natures and real stat formulas
│       ├── damage.py            # Gen 3 damage formula
│       ├── matchup.py           # KO counts, speed, matchup summary
│       ├── trainers.py          # trainer loader, builds full Pokémon
│       ├── tools.py             # functions exposed to the agent
│       └── agent.py             # tool schemas, run_tool and the agent loop
├── tests/
└── README.md
```

## Getting started

Requires Python 3.12 or newer.

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux / macOS
pip install -e .
pip install pytest
pytest
```

The first test run downloads some data from PokeAPI and stores it in `data/cache/`. Later runs read the cache.

### Running the agent

The agent uses a free LLM tier through an OpenAI-compatible API (Groq by default). Create a free API key and set it as an environment variable. **Never put the key in the code or in a commit.**

```
$env:GROQ_API_KEY = "your-key"      # PowerShell, current terminal only
python chat.py
```

The provider and model are set by the base URL and the `MODEL` constant in `src/nuzlocke/agent.py`. Because the code uses the OpenAI-compatible format, switching to another provider (or to a local model served by Ollama) is mostly a matter of changing those values and the key. Free tiers have rate limits and may change over time.

### Regenerating the type chart

Makes 17 requests, so please do it sparingly:

```python
from nuzlocke.pokeapi import build_type_chart
# then save the result to data/type_chart_gen3.json
```

## Assumptions about trainer Pokémon

Trainer data (species, levels, moves, held items) comes from Bulbapedia. The hidden values that determine a trainer Pokémon's real stats are **assumptions**, not verified data:

- **IVs:** 31 in every stat
- **EVs:** 0 in every stat
- **Nature:** neutral (Hardy)
- **Ability:** the first non-hidden ability of the species

These defaults keep the calculations reproducible. The actual game may use different values, so enemy stats can differ by a few points from what this project computes. Damage estimates should be read as approximations, not exact predictions.

The same defaults are used for **your** Pokémon in the `matchup` tool until the game state is read from the emulator.

## Known limitations

**Damage calculation does not consider yet:**

- Critical hits and stat stages
- Move accuracy (a 95% move is treated as always hitting)
- Weather, screens (Reflect / Light Screen) and held items
- Abilities (Guts, Flash Fire, Levitate, Wonder Guard...)
- Double battles
- Fixed-damage moves (Seismic Toss, Night Shade, Dragon Rage), which currently count as 0 damage
- Move priority and paralysis (they change who moves first)

**The `matchup` tool:**

- Does not check that your species can actually learn the move you pass.
- Picks the enemy move with the highest maximum damage against you. The game's real AI does not follow exactly this rule.

**The agent:**

- It depends on a free LLM tier, so answers can vary and rate limits can interrupt a conversation.
- Only one trainer is available so far, so most questions about other leaders get a "no data" answer.

**Pending verification:** whether the game guarantees a minimum of 1 damage on a hit (to be checked against `pret/pokeemerald`).

## Roadmap

- [x] Core data models and validation
- [x] Species, moves and types from PokeAPI, with a local cache
- [x] Gen 3 type chart, moves and physical/special split
- [x] Real stat calculation (natures, IVs, EVs)
- [x] Damage calculation, validated against a Gen 3 calculator
- [x] Matchup summary (KO counts, speed)
- [x] First trainer (Roxanne) and agent tools
- [x] LLM agent loop with tool use (terminal)
- [ ] The other gym leaders, the rival, the Elite Four and the Champion
- [ ] Verify trainer IVs, nature and ability against `pokeemerald`
- [ ] Web interface for the chat
- [ ] Level caps per badge
- [ ] Critical hits, accuracy and stat stages
- [ ] Nuzlocke rules engine (first encounter per route, permadeath, nicknames, graveyard)
- [ ] Run persistence (team, deaths, captures, history)
- [ ] Type coverage analysis and capture recommendations
- [ ] Reading the game state from the mGBA emulator (Lua scripting)
- [ ] Run dashboard
- [ ] Ruff and CI with GitHub Actions

## ROMs and legal

This repository does **not** include ROMs or save files, and never will. To use the emulator integration you must provide your own legally obtained copy of the game.

Pokémon is a trademark of Nintendo, Game Freak and Creatures Inc. This is a fan project and is not affiliated with them.

## Data sources

- Game data from [PokeAPI](https://pokeapi.co/), a free service. Please be considerate with request volume.
- Trainer teams from [Bulbapedia](https://bulbapedia.bulbagarden.net/).
- Damage formula from Bulbapedia, checked against a Gen 3 damage calculator.