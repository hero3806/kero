import asyncio
import logging
import random
import traceback
from dotenv import load_dotenv
import os
import asyncio
import discord
from discord.ext import commands
from googletrans import Translator

load_dotenv('token.env')                                #############################################
token = os.environ.get('TOKEN1')                        #                                           #
                                                        #            TOKEN INITIALIZATION           #
intents = discord.Intents.all()                         #############################################


client=commands.Bot(command_prefix='$', intents=intents)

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
            
@client.event
async def on_ready():
    print(f"Logged in as: {client.user}")
        
@client.command()
async def sync(ctx:commands.Context):
    await client.tree.sync()
    try:
        synced_commands = await client.tree.sync()
        print(f"Synced {len(synced_commands)} commands.")
    except Exception as e:
        logging.error(f"ERROR FOUND!: {traceback.format_exc()}")

async def load():   
    for filename in os.listdir("./cogs"):
        if filename.endswith(".py"):
            await client.load_extension(f"cogs.{filename[:-3]}")

async def main():
        async with client:
            await load()
            await client.start(token)
        
asyncio.run(main())