import json
import os

def get_json(filepath) -> dict:
    try:
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf8") as f:
                return json.load(f)

        return {}
    except json.JSONDecodeError as e:
        print(f'[JSON] Invalid JSON in {filepath}: {e}')
        return {}
    
    except Exception as e:
        print(f"[JSON] Failed to read {filepath}: {e}")
        return {}

def dump_json(filepath:str, dictionary:dict):
    dirpath = os.path.dirname(filepath)
    if dirpath:
        os.makedirs(dirpath, exist_ok=True)

    with open(filepath, "w", encoding="utf8") as f:
        json.dump(dictionary, f, sort_keys=True, indent=4, ensure_ascii=False)