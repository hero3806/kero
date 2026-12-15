import asyncio

import uvicorn
import discord
from dotenv import load_dotenv
load_dotenv()

from structs.bot import Kero
from structs import apiserver

import os

TOKEN = os.environ["TOKEN"]

client = Kero()

@client.event
async def on_ready():
    print(f"[KERO] Logged in as: {client.user.name}#{client.user.discriminator}")
    await client.change_presence(activity=discord.Game(name="/game chess"), status=discord.Status.idle)
            
async def main():
    config = uvicorn.Config(
        apiserver.app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8080")),
        loop="asyncio",
    )
    server = uvicorn.Server(config)

    async with client:
        await asyncio.gather(
            client.start(TOKEN),
            server.serve(),
        )
        
asyncio.run(main())