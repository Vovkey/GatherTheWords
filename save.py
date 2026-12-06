import json
from json.decoder import JSONDecodeError
from pathlib import Path

from paths import data_dir

SAVE_PATH = data_dir() / "save.json"

def _load():
    try:
        return json.loads(SAVE_PATH.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def get_best(key):
    return _load().get(key, 0)

def record(key, score):
    data = _load()
    if score > data.get(key, 0):
        data[key] = score
        SAVE_PATH.write_text(json.dumps(data, indent=2))
        return True
    return False
