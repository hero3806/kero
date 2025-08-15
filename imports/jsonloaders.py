from supabase import create_client, Client
import json
import os

class JSON():
    def __init__(self):
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        self.bucket_name = os.getenv("SUPABASE_BUCKET")
        self.supabase: Client = create_client(url, key)
    
    def upload_to_storage(self, file_path):
        with open(file_path, "rb") as f:
            try:
                # Try to upload
                self.supabase.storage.from_(self.bucket_name).upload(os.path.basename(file_path), f)
            except Exception as e:
                # If file exists, update it
                self.supabase.storage.from_(self.bucket_name).update(os.path.basename(file_path), f)
    
    def download_from_storage(self, filename, local_path):
        try:
            data = self.supabase.storage.from_(self.bucket_name).download(filename)
        except Exception:
            # File not found: create empty JSON locally and upload
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            with open(local_path, "w", encoding="utf8") as f:
                json.dump({}, f)
            self.upload_to_storage(local_path)
            data = self.supabase.storage.from_(self.bucket_name).download(filename)

        with open(local_path, "wb") as f:
            f.write(data)

    @classmethod
    async def load_json(cls, file: str, download: bool = True) -> dict:
        instance = cls()
        filename = os.path.basename(file)
        os.makedirs(os.path.dirname(file), exist_ok=True)

        if download:
            instance.download_from_storage(filename, file)
        
        try:
            if os.path.exists(file):
                with open(file, "r", encoding="utf8") as f:
                    dictionary = json.load(f)
            else:
                dictionary = {}
        except json.JSONDecodeError:
            dictionary = {}

        return dictionary
    
    @classmethod
    async def dump_json(cls, file: str, dict: dict, upload: bool = True):
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)
        
        if upload:
            instance = cls()
            instance.upload_to_storage(file)