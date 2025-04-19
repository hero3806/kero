import json
import os

class JSON():
    
    def load_json(file) -> dict:
        os.makedirs(os.path.dirname(file), exist_ok=True)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    dictionary = json.load(f)
            else:
                dictionary = {}
        except json.JSONDecodeError:
            dictionary = {}
            
        return dictionary
    
    def dump_json(file, dict):
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)