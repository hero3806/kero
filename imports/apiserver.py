from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from discord.ext import commands

app = FastAPI()

client: commands.Bot = None  # will be injected from main.py

latest_message = None

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://mere-xylina-kerosene-0475a61e.koyeb.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/message")
async def handle_message(text: str):
    if not client:
        return JSONResponse(content={"error": "Client not initialized"}, status_code=500)
    
    cog = client.get_cog("RBchat")
    if cog:
        await cog.send_to_discord(text)
        return JSONResponse(content={"reply": f"Discord received: {text}"})
    return JSONResponse(content={"reply": "Error: RBchat cog not loaded"}, status_code=500)

@app.get("/api/latest")
async def get_latest():
    if latest_message:
        return latest_message
    return {"message": None, "author": None}