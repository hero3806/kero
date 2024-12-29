import asyncio
from dotenv import load_dotenv
import os
import asyncio
from tokenize import String
import discord
from discord.ext import commands
from discord import app_commands

load_dotenv('token.env')                                #############################################
token = os.environ.get('TOKEN1')                        #                                           #
                                                        #            TOKEN INITIALIZATION           #
intents = discord.Intents.all()                         #############################################


client=commands.Bot(command_prefix='$', intents=intents)


#@app_commands.allowed_installs(guilds=True, users=True)
#@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True) for now bbg
@client.tree.command(
    name="say",
    description="say stuff idfk",
    guild=discord.Object(id=1290743571023925279)
)
async def sayChat(ctx:discord.Interaction,msg:str):
    if not msg:
        await ctx.response.send_message("on skibidi, its giving sigma")
    else:
        await ctx.response.send_message(msg)
        
@client.event
async def on_ready():
    await client.tree.sync()
    print(f"Logged in as: {client.user}")
        

async def load():
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            await client.load_extension(f"cogs.{filename[:-3]}")

async def main():
        async with client:
            await load()
            await client.start(token)
        
asyncio.run(main())