import re
from urllib.parse import urlparse

import discord

import aiohttp

from discord import app_commands
from discord.ext import commands

from structs.bot import Kero
from structs.messages import Messages

from .Polling.view import PollView
from .Polling.poll import Poll

from .Search.service import SearchService
from .Search.container import SearchResults, MedalVideo
from .Minecraft.modrinth import ModsPage
from .Minecraft import service as Modrinth
        
class Utilities(commands.Cog):
    def __init__(self, client: Kero):
        self.client = client
        self.search_service = SearchService()
        
    async def cog_load(self):
        await self.search_service.load()
        
    async def cog_unload(self):
        await self.search_service.close()
    
    def parse_time(self, time_str: str) -> int:
        """Parses time like 10s, 5m, 2h, 1d into seconds"""
        units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        if time_str[-1] not in units:
            raise ValueError("Invalid unit")
        try:
            amount = int(time_str[:-1])
        except:
            raise ValueError("Invalid amount")
        return amount * units[time_str[-1]]
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="poll",
        description="Create an anonymous poll!"
    )
    async def poll(
        self,
        inter: discord.Interaction,
        question: str,
        option1: str,
        option2: str,
        option3: str | None = None,
        option4: str | None = None,
        option5: str | None = None,
        option6: str | None = None,
        time: str = "1d"
    ):
        options = [
            option
            for option in (option1, option2, option3, option4, option5, option6) if option is not None
        ]

        parsed = self.parse_time(time)
        
        poll = Poll(question, options, parsed)
        view = PollView(poll)
        
        embed = view.make_embed()
        await inter.response.send_message(embed=embed, view=view)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="mods",
        description="Search through Minecraft mods! (powered by Modrinth)"
    )
    async def mods(self, inter: discord.Interaction, query: str | None = None):
        await inter.response.defer()
        
        mods = await Modrinth.get_mods(query)
        
        if not mods:
            await inter.followup.send(f"No mods found for `{query}`.")
            return
        
        view = discord.ui.LayoutView()
        view.add_item(ModsPage(mods))
        
        await inter.followup.send(view=view)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="modpacks",
        description="Search through Minecraft modpacks! (powered by Modrinth)"
    )
    async def mods(self, inter: discord.Interaction, query: str | None = None):
        await inter.response.defer()
        
        modpacks = await Modrinth.get_modpacks(query)
        
        if not modpacks:
            await inter.followup.send(f"No modpacks found for `{query}`.")
            return
        
        view = discord.ui.LayoutView()
        view.add_item(ModsPage(modpacks))
        
        await inter.followup.send(view=view)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="search",
        description="Search through Google and quckly see the search results!"
    )
    async def search(self, inter: discord.Interaction, query: str):
        try:
            await inter.response.defer()
            
            results = self.search_service.search_duckduckgo(query, 8)
            
            container = SearchResults(results)
            view = discord.ui.LayoutView(timeout=None)
            
            view.add_item(container)
            
            await inter.followup.send(view=view)
        except Exception as e:
            print(e)
            
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="medal",
        description="Embed Medal clips!"
    )
    async def medal(self, inter: discord.Interaction, url: str):
        try:
            video = await self.search_service.get_medal_video(url)
            
            if video.error or (not video.url):
                return await inter.response.send_message(embed=Messages.error(video.error))
            
            view = discord.ui.LayoutView()
            container = MedalVideo(video)
            
            view.add_item(container)
            
            await inter.response.send_message(view=view)
        except Exception as e:
            print(e)
        
        
        
async def setup(bot: Kero):
    await bot.add_cog(Utilities(bot))