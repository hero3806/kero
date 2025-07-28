import asyncio
import fcntl
import logging
import random
import traceback
import os   
import asyncio
import discord
from imports import apiserver
from discord.ext import commands
from googletrans import Translator
from discord.ext import commands
from imports.keep_alive import start_web_server
from dotenv import load_dotenv
import socket
import requests

load_dotenv()

TOKEN1 = 'TOKEN1'
TOKEN2 = 'TOKEN2'

# Automatically set prefix depending on host
try:
    hostname = socket.gethostname()
    public_ip = requests.get("https://api.ipify.org").text
    if "racial-takin-skibidiorg-79711620.koyeb.app" in public_ip or "koyeb" in hostname:
        PREFIX = '$'
    else:
        PREFIX = '%'
except Exception as e:
    print(f"[KERO] Error determining host: {e}")
    PREFIX = '%'
    
FOXY_PREFIX = '%'

token1 = os.getenv(TOKEN1)
token2 = os.getenv(TOKEN2)

intents = discord.Intents.all() 
intents.voice_states = True

client=commands.Bot(command_prefix=PREFIX, intents=intents)
foxy=commands.Bot(command_prefix=FOXY_PREFIX, intents=intents)

apiserver.client = foxy

client.description="An all-in-one bot with features such as Games, Karma, Grabbers[Profile Pics, etc.] and moderation!"
client.help_command=None
foxy.help_command=None
    
LOCK_FILE = "bot.lock"
lock_file = None

def acquire_lock():
    global lock_file    
    try:    
        lock_file = open(LOCK_FILE, "w")
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("The bot is already running.")
        exit(1)

def release_lock():
    global lock_file
    if lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_UN)
        lock_file.close()
        os.remove(LOCK_FILE)
        
acquire_lock()

@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@discord.app_commands.user_install()
@client.tree.command(
    name="say",
    description="say stuff idfk"
)
async def sayChat(interaction:discord.Interaction, msg: str):
    if not msg:
        await interaction.response.send_message("on skibidi, it's giving sigma")
    else:
        await interaction.response.send_message(msg)
        
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@discord.app_commands.user_install()
@client.tree.command(
    name="gay",
    description="r8 if they're gay or not"
)
async def gay(interaction:discord.Interaction, user: discord.User):
    perc = random.randint(0,500)
    embed = discord.Embed(
        title="gay r8 machine",
        description=f"{user.name.replace('#0', '')} is {str(perc)}% gay.",
        color=discord.Colour.from_rgb(47, 49, 54)
    )
    await interaction.response.send_message(embed=embed)
    
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@discord.app_commands.user_install()
@client.tree.command(
    name="translate",
    description="Translate Text!"
)
async def translate(interaction:discord.Interaction, text:str):
    try:
        translator = Translator()
        result = translator.translate(text)
        await interaction.response.send_message(embed=discord.Embed(
            title="Translater: ",
            description=f"Original Text: {text} \n\n **Translated Text: ** {result.text}"
        ))
    except Exception as e:
        print(f"ERROR FOUND!: {e}")
        
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@discord.app_commands.user_install()
@client.tree.command(
    name="simp",
    description="rate their simp meter (accurate)"
)
async def simping(interaction: discord.Interaction,user:discord.User):
    """Sends really accurate simp percentage of a user (not rigged)"""
    perc = random.randint(0,5000)
    embed = discord.Embed(
        title="simp r8 machine",
        description=f"{user.name.replace('#0', '')} is {str(perc)}% a simp.",
        color=discord.Colour.from_rgb(47, 49, 54)
    )
    
    await interaction.response.send_message(embed=embed)
    
@discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@discord.app_commands.user_install()
@client.tree.command(
    name="bna",
    description="ban them (ITS FAKE)"
)
async def bna(interaction: discord.Interaction,user:discord.User, reason:str = "No reason provided"):
    """bans them for real fr fr"""
    try:
        embed=discord.Embed(
                title=f":white_check_mark: Succesfully Banned {user.name.replace('#0', '')}",
                description=f"`Duration:` Permanent\n `Reason:` {str(reason)}",
                color=discord.Colour.green()
        )
        await interaction.response.send_message(embed=embed)
    except Exception as e:
        print(f"ERROR FOUND I COMMAND \'bna\': {e}")
    

@client.event
async def on_ready():
    print(f"Logged in as: {client.user}")
        
@client.command()
async def sync(ctx:commands.Context):
    print("Syncing!")
    await ctx.send("Syncing Tree!")
    try:
        synced_commands = await client.tree.sync()
        print(f"Synced {len(synced_commands)} commands.")
        await ctx.send(f"Synced {len(synced_commands)} commands.")
    except Exception as e:
        logging.error(f"ERROR FOUND!: {traceback.format_exc()}")
        
@client.command()
@commands.is_owner()
async def update(ctx:commands.Context):
    """ur not gonna need to use this :/"""
    
    try:
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py") and not filename.endswith("rbchat.py"):
                await client.reload_extension(f"cogs.{filename[:-3]}")
        await ctx.send(embed=discord.Embed(
            title="<:tick:1352674451099095180> Succesfully updated the bot!",
            description="Updates applied from all the cogs! <:silly:1352921704376045638>",
            color=discord.Color.green()
        ))
    except:
        logging.error(f"ERROR FOUND!: {traceback.format_exc()}")
        await ctx.send(embed=discord.Embed(
            title="<:x1:1352897564625862656> Fatal Error!",
            description="<:scream:1352674468878614548> Could not reload cogs, Check your terminal for more information.",
            color=discord.Color.red()
        ))

@client.command()
async def ping(ctx:commands.Context):
    try:
        await ctx.send(f"Pong! `{round(client.latency, 4)}ms`") 
    except Exception as e:
        print(e)
        
async def load():   
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py") and not filename.endswith("rbchat.py"):
            await client.load_extension(f"cogs.{filename[:-3]}")

async def load_rbchat():
    await foxy.load_extension(f"cogs.rbchat")    

async def main():
    async with client, foxy:
        start_web_server()
        await load()
        await load_rbchat()
        await asyncio.gather(
            client.start(token1),
            foxy.start(token2)
        )
        
try:
    asyncio.run(main())
finally:
    release_lock()