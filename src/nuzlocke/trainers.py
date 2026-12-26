import json
from pathlib import Path

from nuzlocke.models import Trainer

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "trainers_emerald.json"

def load_trainers() -> list[Trainer]:
    """Lê o JSON e valida cada treinador com o Pydantic."""
    with open(DATA_PATH) as f:
        raw = json.load(f)
    return [Trainer(**item) for item in raw]