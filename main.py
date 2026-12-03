import asyncio

from dotenv import load_dotenv
load_dotenv()

from structs.bot import Kero

import os

TOKEN = os.environ["TOKEN"]

client = Kero()

@client.event
async def on_ready():
    print(f"[KERO] Logged in as: {client.user.name}#{client.user.discriminator}")
            
async def main():
    async with client:
        await client.start(TOKEN)
        
asyncio.run(main())