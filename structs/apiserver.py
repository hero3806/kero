from fastapi import FastAPI

app = FastAPI()

@app.get("/keep-alive")
async def keep_alive():
    return {"reply": "Keeping alive"}