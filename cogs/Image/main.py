import datetime
import io
import random
import re
from urllib.parse import parse_qs, unquote, urlparse

import discord
from discord import app_commands
from discord.ext import commands
import requests

from structs.emojis import Emojis
from structs.messages import Messages

from .utils.convert import get_image_bytes
from structs import attachments, enum

from .model import Model
from .togif import GIFButton

import qrcode

class Image(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
        
    celebrity_appcommand = app_commands.Group(
        name="celebrity",
        description="Fetch your favourite celebrities' random images!",
        allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
        allowed_installs=app_commands.AppInstallationType(user=True)
    )
    
    def get_image(self, title : str):
        try:
            headers = {
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/139.0.0.0 Safari/537.36"
                ),
                "Referer": "https://duckduckgo.com/",
            }

            # Get a proper VQD token
            response = requests.get(
                "https://duckduckgo.com/",
                params={"q": title},
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()

            match = re.search(r'vqd=["\']?(\d+-\d+)', response.text)

            if not match:
                raise RuntimeError("Could not obtain DuckDuckGo VQD token")

            vqd = match.group(1)

            # Image search
            response = requests.get(
                "https://duckduckgo.com/i.js",
                params={
                    "q": title,
                    "o": "json",
                    "vqd": vqd,
                    "f": ",,,",
                    "p": "1",
                },
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()

            results = response.json().get("results", [])

            if not results:
                return None

            return random.choice(results)["image"]

        except Exception as e:
            print(f"[Image Search Error] {e}")
            return None
    
    @attachments.require_attachment()
    @commands.command()
    async def caption(self, ctx: commands.Context, attachment: discord.Attachment):
        model = Model(attachment)
        buffer = await model.generate_caption_image()
        
        view = discord.ui.View()
        view.add_item(GIFButton())
        
        await ctx.send(
            file=discord.File(
                fp=buffer,
                filename="kero_caption.png"
            ),
            view=view
        )
    
    @attachments.require_attachment()
    @commands.command()
    async def togif(self, ctx:commands.Context, attachment: discord.Attachment):
        bytes = await get_image_bytes(attachment)
        gif = Model.convert_to_gif(bytes)
        
        await ctx.send(
            content="Converted to GIF!",
            file=discord.File(
                fp=gif,
                filename="kero.gif"
            )
        )
        
    
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="caption",
        description="Generates a caption image."
    )
    async def app_caption(self, inter: discord.Interaction, attachment: discord.Attachment, caption:str = None):
        await inter.response.defer(thinking=True)
        
        model = Model(attachment)
        buffer = await model.generate_caption_image(caption)
        
        view = discord.ui.View()
        view.add_item(GIFButton())
        
        await inter.followup.send(
            file=discord.File(
                fp=buffer,
                filename="kero_caption.png"
            ),
            view=view
        )
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="imagetogif",
        description="Generates a GIF."
    )
    async def app_togif(self, inter:discord.Interaction, attachment: discord.Attachment):
        bytes = await get_image_bytes(attachment)
        gif = Model.convert_to_gif(bytes)
        
        await inter.response.send_message(
            content="",
            file=discord.File(
                fp=gif,
                filename="kero.gif"
            )
        )
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="qr",
        description="Generates a QR code from the given text."
    )
    async def qr(self, inter: discord.Interaction, text: str):
        img = qrcode.make(text)

        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        file = discord.File(buffer, filename="qrcode.png")

        embed = Messages.embed_factory(
            title="Here's your QRcode!",
            description=f"Text: ||{text}||\n{Emojis.WARNING} **PLEASE DO NOT SCAN RANDOM QRCODES!**",
            img_url="attachment://qrcode.png"
        )
        
        await inter.response.send_message(
            embed=embed,
            file=file
        )
        
    @celebrity_appcommand.command(
        name="sabrinacarpenter", 
        description="Get the latest sabrina carpenter pictures!"
    )
    async def celeb_sabrinacarpenter(self, inter: discord.Interaction, extra_query: str = ""):
        await inter.response.defer(thinking=True)
        image = self.get_image(f"sabrina carpenter {extra_query}")
        
        embed = Messages.embed_factory(title="Search results for Sabrina Carpenter:", img_url=image)
        await inter.followup.send(embed=embed)
        
    @celebrity_appcommand.command(
        name="madisonbeer",
        description="Get the latest Madison Beer pictures!"
    )
    async def celeb_madisonbeer(self, inter: discord.Interaction, extra_query: str = ""):
        await inter.response.defer(thinking=True)
        image = self.get_image(f"madison beer {extra_query}")
        
        embed = Messages.embed_factory(title="Search results for Madison Beer:", img_url=image)
        await inter.followup.send(embed=embed)
    

async def setup(bot: commands.Bot):
    await bot.add_cog(Image(bot))