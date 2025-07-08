import asyncio
import base64
import os
import traceback
from typing import Optional
from aiohttp import request
import discord
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from discord.ext import commands
from fastapi import WebSocket
import httpx
from pydantic import BaseModel
app = FastAPI()

client: commands.Bot = None  # will be injected from main.py

fastapi_loop = None
latest_message = None
TENOR_API_KEY = "AIzaSyB4qqIaCgYC19_iTlTbOaj1_NsChdBve6M"

clients = []

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://mere-xylina-kerosene-0475a61e.koyeb.app", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ClickedChannelBody(BaseModel):
    channel:str
    
class MessageBody(BaseModel):
    text: str
    channel: str
    reply_to: Optional[str] = None
    
class TenorURL(BaseModel):
    url: str

class ReactBody(BaseModel):
    message_id: str
    reaction: str
    channel_id: str
# Store FastAPI's event loop at startup for use elsewhere
@app.on_event("startup")
async def store_loop():
    global fastapi_loop
    
    fastapi_loop = asyncio.get_event_loop()
    
@app.post("/api/react")
async def react(data: ReactBody):
    async def do_react():
        channel = await client.fetch_channel(int(data.channel_id))
        msg = await channel.fetch_message(int(data.message_id))
        await msg.add_reaction(data.reaction)
    
    try:
        future = asyncio.run_coroutine_threadsafe(do_react(), client.loop)
        future.result()  # Waits for it to finish, will raise exception if it fails
        return {"status": "success"}
    except Exception as e:
        print(f"Error in /api/react: {e}")
        return JSONResponse(content={"error": str(e)}, status_code=500)
    
@app.post("/api/resolve-tenor")
async def resolve_tenor(data: TenorURL):
    url = data.url
    if not url:
        return {"error": "No URL provided"}

    try:
        # Extract ID from Tenor URL
        import re
        match = re.search(r'-(\d+)$', url)
        if not match:
            return {"error": "Invalid Tenor URL"}
        
        gif_id = match.group(1)
        async with httpx.AsyncClient() as client:
            res = await client.get(f"https://tenor.googleapis.com/v2/posts?ids={gif_id}&key={TENOR_API_KEY}")
            json = res.json()
            gif_url = json["results"][0]["media_formats"]["gif"]["url"]
            print(gif_url)
            return {"gif_url": gif_url}
        
    except Exception as e:
        print(f"ERROR: {e}\n----------------------------")
        traceback.format_exc()
        return {"error": str(e)}
    
@app.post("/api/newmessage")
async def handle_message(request: Request, body: MessageBody):
    if not client:
        return JSONResponse(content={"error": "Client not initialized"}, status_code=500)


    #if request.cookies.get("auth") != "loggedin":
    #    return JSONResponse(content={"error": "Unauthorized"}, status_code=403)
   
    #origin = request.headers.get("origin")
    #if origin != "https://mere-xylina-kerosene-0475a61e.koyeb.app":
    #    return JSONResponse(content={"error": "Unauthorized origin"}, status_code=403)
    
    cog = client.get_cog("RBchat")
    if cog:
        channel_id = int(body.channel)
        channel = client.get_channel(channel_id)

        if channel is None:
            return JSONResponse(content={"error": "Invalid channel ID"}, status_code=400)

        loop = client.loop
        if body.reply_to:
            future = asyncio.run_coroutine_threadsafe(
                cog.send_to_discord(body.text, int(body.channel), reply_to=body.reply_to),
                loop
            )
            
            future.result()
            return JSONResponse(content={"reply": f"Discord received: {body.text}"})
        else:
            future = asyncio.run_coroutine_threadsafe(
                cog.send_to_discord(body.text, int(body.channel)),
                loop
            )
            
            future.result()
            return JSONResponse(content={"reply": "Message sent via webhook (non-reply)"})
    return JSONResponse(content={"reply": "Error: RBchat cog not loaded"}, status_code=500)

@app.post("/api/clicked-channel")
async def channel_clicked(request: Request, body: ClickedChannelBody):
    channel_id = int(body.channel)
    channel = client.get_channel(channel_id)
    
    async def fetch_messages():
        
        messages = []
        cog = client.get_cog("RBchat")
        if cog:
            messages = await cog.get_messages(channel)
            
        return messages
        
    future = asyncio.run_coroutine_threadsafe(fetch_messages(), client.loop)
    messages = future.result()
    
    return JSONResponse(content={"messages": messages})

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
    
    channels_only = [c for c in guild.channels if c.type != discord.ChannelType.category]
    sorted_channels = sorted(channels_only, key=lambda c: (c.category.position if c.category else -1, c.position))

    for channel in sorted_channels:
        if channel.type == discord.ChannelType.category: continue
        
        category_name = channel.category.name if channel.category else "No Category"
        if category_name not in categories:
            categories[category_name] = []
        
        categories[category_name].append({
            "id": str(channel.id),
            "name": channel.name,
            "type": str(channel.type)
        })
        
    return JSONResponse(content={"channels": categories})

@app.get("/api/get-messages")
async def get_messages():
    channel = client.get_channel(1385653150698045650)
    
    async def fetch_messages():
        
        messages = []
        cog = client.get_cog("RBchat")
        if cog:
            messages = await cog.get_messages(channel)
            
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
        
