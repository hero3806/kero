import threading
import uvicorn

def start_web_server():
    def run():
        uvicorn.run("main:app", host="0.0.0.0", port=8080)
    thread = threading.Thread(target=run, daemon=True)
    thread.start()