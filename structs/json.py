import json
import os
        
class JSON:
    def __init__(self, filepath:str):
        self.filepath = filepath
        self.json = self._get_json()
        
    def _get_json(self) -> dict:
        try:
            if os.path.exists(self.filepath):
                with open(self.filepath, "r", encoding="utf8") as f:
                    return json.load(f)

            return {}
        except json.JSONDecodeError as e:
            print(f'[JSON] Invalid JSON in {self.filepath}: {e}')
            return {}
        
        except Exception as e:
            print(f"[JSON] Failed to read {self.filepath}: {e}")
            return {}
        
    def save(self):
        dirpath = os.path.dirname(self.filepath)
        if dirpath:
            os.makedirs(dirpath, exist_ok=True)

        with open(self.filepath, "w", encoding="utf8") as f:
            json.dump(self.json, f, sort_keys=True, indent=4, ensure_ascii=False)