import asyncio

import discord
from discord.ext import commands
from dotenv import load_dotenv
import os

load_dotenv()
TOKEN = os.getenv('TOKEN')

# Automatically set prefix depending on host
env = os.getenv("KERO_ENV", "local")
if env == "koyeb":
    PREFIX = '$'
else:
    PREFIX = '%'
    
intents = discord.Intents.all()

client=commands.Bot(
    command_prefix=PREFIX,
    intents=intents
)

@client.event
async def on_ready():
    print(f"Logged in as: {client.user.name}#{client.user.discriminator}")

async def load():
    for command_dir_name in os.listdir("./cogs"):
        cog_dir = os.path.join("./cogs", command_dir_name)

        if not os.path.isdir(cog_dir):
            continue

        for filename in os.listdir(cog_dir):
            if (filename.endswith(".py") and not filename.startswith("__")) and filename.startswith("main"):
                await client.load_extension(
                    f"cogs.{command_dir_name}.{filename[:-3]}"
                )
            
async def main():
    async with client:
        await load()
        await client.start(TOKEN)
        
asyncio.run(main())