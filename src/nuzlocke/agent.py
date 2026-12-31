import json
import os

from openai import OpenAI, RateLimitError

from nuzlocke.tools import get_trainer, list_trainers, matchup

DEBUG = os.environ.get("NUZLOCKE_DEBUG") == "1"

MODEL = "openai/gpt-oss-120b"
MAX_STEPS = 5

SYSTEM_PROMPT = """Você é o Nuzlocke Coach, assistente de Nuzlocke para Pokémon Emerald (Gen 3).

Regras:
- Responda sempre em português, em linguagem natural e curta. Nunca cole o JSON das ferramentas na resposta: explique o resultado com as suas palavras.
- Nunca responda times, níveis, golpes ou dano de memória. Para qualquer dado de jogo, chame uma ferramenta antes.
- Para perguntas de confronto (quem ganha, quanto dano, quantos golpes), use matchup.
- Se o usuário mudar só o golpe, o nível ou o Pokémon, chame matchup de novo mantendo o resto do contexto da conversa.
- Se uma ferramenta devolver erro, diga isso ao usuário. Se houver o campo available, informe as opções. Não invente dados.
- Os resultados de matchup são estimativas: mencione as suposições (IVs, natureza) em uma frase.
- Se faltar algum dado para chamar a ferramenta, pergunte ao usuário.
- Para saber quais treinadores existem, use list_trainers. Nunca cite treinadores, cidades, insígnias, níveis ou golpes que não tenham vindo de uma ferramenta nesta conversa.
- Se o usuário perguntar por algo fora dos dados (outros líderes, o rival, a Elite Four), diga que ainda não há dados e liste só o que list_trainers devolver.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_trainer",
            "description": (
                "Returns the team of a trainer (gym leader, rival ...) in Pokemon"
                "Emerald: species, levels and moves."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Trainer name, for example Roxane",
                    },
                },
                "required": ["name"],
            },
        },
    },
    # a ferramenta matchup: sua parte
    {
        "type": "function",
        "function": {
            "name": "matchup",
            "description": (
                "Compares the player's Pokémon against one Pokémon of a trainer "
                "in Pokémon Emerald. Returns who moves first, the damage range of "
                "each side's move and how many its it takes to KO. Use it for "
                "questions like 'can my Mudkip beat Roxanne's first Pokémon'. "
                "The result in an estimante based on stated assumptions."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "trainer": {
                        "type": "string",
                        "description": "Trainer name, for example Roxanne",
                    },
                    "slot": {
                        "type": "integer",
                        "description": (
                            "Position of the enemy Pokémon in the trainer's team, "
                            "starting at 1 (1 is the first Pokémon)"
                        ),
                    },
                    "species": {
                        "type": "string",
                        "description": (
                            "The player's Pokémon species in English, lowercase, "
                            "for example mudkip"
                        ),
                    },
                    "level": {
                        "type": "integer",
                        "description": "the player's Pokémon level, from 1 to 100",
                    },
                    "move": {
                        "type": "string",
                        "description": (
                            "the move the player's Pokémon uses, in English, "
                            "lowercase and with hyphens, for example water-gun"
                        ),
                    },
                },
                "required": ["trainer", "slot", "species", "level", "move"]
            },
        },
    },
    {            
        "type": "function",
        "function": {
            "name": "list_trainers",
            "description": (
                "Lists every trainer that has data available (name, role, location, "
                "badge, team size). Use it when the user asks which trainers or "
                "gym leaders you know, or before answering about a trainer you are "
                "not sure exists."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

TOOL_FUNCTIONS = {
    "get_trainer": get_trainer,
    "list_trainers": list_trainers,
    "matchup": matchup,
}

def run_tool(name: str, arguments: dict) -> str:
    """Executa uma ferramenta e devolve o resultado como texto JSON."""
    if name not in TOOL_FUNCTIONS:
        return json.dumps({"error": "unknown tool"})
    function = TOOL_FUNCTIONS[name]
    try:
        result = function(**arguments)
    except TypeError as exc:
        return json.dumps({"error": f"invalid arguments: {exc}"})

    return json.dumps(result)

def _get_client() -> OpenAI:
    """Cria o cliente só quando for usado, para importar o arquivo não exigir chave."""
    return OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.environ["GROQ_API_KEY"]
    )

def _assistant_message(message) -> dict:
    """Converte a resposta do modelo em uma mensagem limpa para o histórico."""
    result = {"role": "assistant", "content": message.content}
    if message.tool_calls:
        result["tool_calls"] = [
            {
                "id": call.id,
                "type": "function",
                "function": {
                    "name": call.function.name,
                    "arguments": call.function.arguments
                },
            }
            for call in message.tool_calls
        ]
    return result

def new_history() -> list:
    """Cria um histórico novo, já com o prompt do sistema."""
    return [{"role": "system", "content": SYSTEM_PROMPT}]

def answer(user_message: str, history: list) -> str:
    """Responde uma pergunta, usando ferramentas quando o modelo pedir."""
    history.append({"role": "user", "content": user_message})
    client = _get_client()

    for _ in range(MAX_STEPS):
        try:
            response = client.chat.completions.create(
                model=MODEL, messages=history, tools=TOOLS,
            )
        except RateLimitError:
            return "Muitas requisições. Espere um minuto e tente novamente."

        message = response.choices[0].message
        history.append(_assistant_message(message))

        if not message.tool_calls:
            return message.content or ""

        for call in message.tool_calls:
            try:
                arguments = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                result = json.dumps({"error": "arguments were not valid JSON"})
            else:
                result = run_tool(call.function.name, arguments)

            history.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })

    return "Não consegui concluir a consulta."