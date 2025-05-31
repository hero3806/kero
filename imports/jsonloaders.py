import base64
import json
import os
import io
import tempfile
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2 import service_account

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
    def load_json(cls, file: str) -> dict:
        instance = cls()
        filename = os.path.basename(file)

        os.makedirs(os.path.dirname(file), exist_ok=True)
        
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
    def dump_json(cls, file, dict):
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)
        
        # Create a temporary instance just for uploading
        instance = cls()
        instance.upload_to_drive(file)