import base64
import json
import os
import io
import tempfile
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account
import asyncpg
import os

class DBManager:
    def __init__(self):
        self.pool = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(dsn=os.getenv("DATABASE_URL"))

    async def close(self):
        await self.pool.close()

    async def fetch_command(self, guild_id: int, command_name: str):
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT response FROM commands WHERE guild_id=$1 AND command=$2",
                guild_id, command_name
            )

    async def add_command(self, guild_id: int, command_name: str, response: str):
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO commands (guild_id, command, response) VALUES ($1, $2, $3) ON CONFLICT (guild_id, command) DO UPDATE SET response = $3",
                guild_id, command_name, response
            )

    async def delete_command(self, guild_id: int, command_name: str):
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM commands WHERE guild_id=$1 AND command=$2",
                guild_id, command_name
            )
            
    async def get_json(self, key: str) -> dict:
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow("SELECT data FROM json_store WHERE key = $1", key)
            return dict(row['data']) if row else {}

    async def set_json(self, key: str, data: dict):
        async with self.pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO json_store (key, data) VALUES ($1, $2) ON CONFLICT (key) DO UPDATE SET data = EXCLUDED.data",
                key, json.dumps(data)
            )
            
class JSON():
    def __init__(self):
        
        # Write credentials to a temporary file
        cred_b64 = os.getenv("GOOGLE_SERVICE_B64")

        if not cred_b64:
            raise ValueError("GOOGLE_SERVICE_B64 is not set")

        # Decode and write to temp file
        decoded = base64.b64decode(cred_b64)

        self.temp_cred_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json", mode='wb')
        self.temp_cred_file.write(decoded)
        self.temp_cred_file.flush()

        self.cred_path = self.temp_cred_file.name
        
    def __del__(self):
        if hasattr(self, 'temp_cred_file') and os.path.exists(self.cred_path):
            os.remove(self.cred_path)

    def upload_to_drive(self, file_path):
        SCOPES = ['https://www.googleapis.com/auth/drive.file']
        creds = service_account.Credentials.from_service_account_file(self.cred_path, scopes=SCOPES)        

        service = build('drive', 'v3', credentials=creds)
        file_metadata = {'name': os.path.basename(file_path)}
        media = MediaFileUpload(file_path, mimetype='application/json')
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        print(f"File uploaded to Drive with ID: {file.get('id')}")
        print(f"Uploaded {file_path} to Google Drive as '{file_metadata['name']}' with ID: {file.get('id')}")
        
    def download_from_drive(self, filename, local_path):
        SCOPES = ['https://www.googleapis.com/auth/drive.file']
        creds = service_account.Credentials.from_service_account_file(self.cred_path, scopes=SCOPES)

        service = build('drive', 'v3', credentials=creds)

        # Find the file by name
        results = service.files().list(
            q=f"name='{filename}' and mimeType='application/json'",
            spaces='drive',
            fields="files(id, name)"
        ).execute()
        items = results.get('files', [])
        if not items:
            print("No matching file found.")
            return

        file_id = items[0]['id']

        # Download it
        request = service.files().get_media(fileId=file_id)
        fh = io.FileIO(local_path, 'wb')
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Downloading {filename}: {int(status.progress() * 100)}%")

        print(f"Downloaded {filename} to {local_path}") 
    

    @classmethod
    async def load_json(cls, file: str, download: bool = True) -> dict:
        if file.startswith("sql://"):
            key = file.replace("sql://", "")
            db = DBManager()
            await db.connect()
            data = await db.get_json(key)
            await db.close()
            return data

        # fallback to original
        instance = cls()
        filename = os.path.basename(file)
        os.makedirs(os.path.dirname(file), exist_ok=True)

        if download:
            instance.download_from_drive(filename, file)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    dictionary = json.load(f)
            else:
                dictionary = {}
        except json.JSONDecodeError:
            dictionary = {}

        return dictionary
    
    @classmethod
    async def dump_json(cls, file: str, dict: dict, upload: bool = True):
        if file.startswith("sql://"):
            key = file.replace("sql://", "")
            db = DBManager()
            await db.connect()
            await db.set_json(key, dict)
            await db.close()
            return
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)
        
        if upload:
            instance = cls()
            instance.upload_to_drive(file)