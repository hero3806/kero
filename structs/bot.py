import os
import aiohttp
import asyncpg
import discord
from discord.ext import commands

from dotenv import load_dotenv

from structs import database
from .colorextracter import ColorExtractor

load_dotenv()

# Automatically set prefix depending on host
env = os.getenv("KERO_ENV", "local")
if env == "koyeb":
    _PREFIX = '$'
else:
    _PREFIX = '%'
    
_intents = discord.Intents.all()

class Kero(commands.Bot):
    def __init__(self):
        super().__init__(
            command_prefix=_PREFIX,
            intents=_intents,
        )

        self.db: asyncpg.Pool | None = None

    async def setup_hook(self):
        self.db = await database.connect()
        print("[KERO] Database Connected!")
        self.session = aiohttp.ClientSession()
        self.color_extractor = ColorExtractor(self.session)
        
        await _load(self)
        
    async def close(self):
        await self.session.close()
        await super().close()
        
async def _load(bot: Kero):
    for command_dir_name in os.listdir("./cogs"):
        cog_dir = os.path.join("./cogs", command_dir_name)

        if not os.path.isdir(cog_dir):
            continue

        for filename in os.listdir(cog_dir):
            if (
                filename.endswith(".py")
                and not filename.startswith("__")
                and filename.startswith("main")
            ):
                await bot.load_extension(
                    f"cogs.{command_dir_name}.{filename[:-3]}"
                )