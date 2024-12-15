import asyncio
from dotenv import load_dotenv
import os
import asyncio
from tokenize import String
import discord
from discord.ext import commands

load_dotenv('token.env')                                #############################################
token = os.environ.get('TOKEN')                         #                                           #
                                                        #            TOKEN INITIALIZATION           #
intents = discord.Intents.all()                         #############################################


client=commands.Bot(command_prefix='$', intents=intents)
        

async def load():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            await client.load_extension(f"cogs.{filename[:-3]}")

async def main():
        async with client:
            await load()
            await client.start(token)
        
asyncio.run(main())