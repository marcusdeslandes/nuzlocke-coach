import json
import os

from openai import OpenAI

from nuzlocke.agent import run_tool

MODEL = "openai/gpt-oss-120b"

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["GROQ_API_KEY"],
)

response = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Diga olá em uma frase."}],
)

# print(response.choices[0].message.content)

