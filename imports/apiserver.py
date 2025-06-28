import asyncio
import base64
import os
from aiohttp import request
import discord
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from discord.ext import commands
from fastapi import WebSocket
from pydantic import BaseModel
app = FastAPI()

client: commands.Bot = None  # will be injected from main.py

latest_message = None

clients = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://mere-xylina-kerosene-0475a61e.koyeb.app", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MessageBody(BaseModel):
    text: str

@app.post("/api/newmessage")
async def handle_message(request: Request, body: MessageBody):
    if not client:
        return JSONResponse(content={"error": "Client not initialized"}, status_code=500)
    
    # Checking validation
    if request.cookies.get("auth") != "loggedin":
        return JSONResponse(content={"error": "Unauthorized"}, status_code=403)
    origin = request.headers.get("origin")
    if origin != "https://mere-xylina-kerosene-0475a61e.koyeb.app":
        return JSONResponse(content={"error": "Unauthorized origin"}, status_code=403)
    
    cog = client.get_cog("RBchat")
    if cog:
        await cog.send_to_discord(body.text)
        return JSONResponse(content={"reply": f"Discord received: {body.text}"})
    return JSONResponse(content={"reply": "Error: RBchat cog not loaded"}, status_code=500)

@app.get("/api/check-password")
async def password(password: str):
    if password == os.getenv("PASS"):
        response = JSONResponse(content={"reply": True})
        response.set_cookie(key="auth", value="loggedin", httponly=True)
        return response
    return JSONResponse(content={"reply": False})
    
@app.get("/keep-alive")
async def keepalive():
    return JSONResponse(content={"reply": "Keeping alive"})

@app.get("/api/get-channels")
async def get_channels():
    guild = client.get_guild(1290743571023925279)
    
    categories = {}
    
    category_lookup = {
        c.id: c.name for c in guild.channels if str(c.type) == discord.ChannelType.category
    }
    
    sorted_channels = sorted(guild.channels, key=lambda c: (c.category.position if c.category else -1, c.position))

    for channel in sorted_channels:
        category_name = category_lookup.get(channel.category_id, "No Category")
        if category_name not in categories:
            categories[category_name] = []
        
        categories[category_name].append({
            "id": channel.id,
            "name": channel.name,
            "type": str(channel.type)
        })
        
    return JSONResponse(content={"channels": categories})

@app.get("/api/get-messages")
async def get_messages():
    async def fetch_messages():
        guild = client.get_guild(1290743571023925279)
        channel = guild.get_channel(1385653150698045650)

        messages = []
        async for message in channel.history(limit=20):
            avatar_bytes = await message.author.avatar.read() if message.author.avatar else None
            avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
            
            messages.append({
                "author": str(message.author.display_name),
                "author_pic": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None,
                "content": message.content,
                "created_at": message.created_at.isoformat()
            })
            
        return messages
        
    future = asyncio.run_coroutine_threadsafe(fetch_messages(), client.loop)
    messages = future.result()

    return JSONResponse(content={"messages": messages})

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()  # keep the connection alive
    except:
        clients.remove(websocket)
        
