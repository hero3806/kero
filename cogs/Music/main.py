from typing import Literal

import discord
from discord import app_commands
from discord.ext import commands

from .service import MusicService, SupportedPlatforms
from .chart import ChartPage

class Music(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    music_appcommand = app_commands.Group(
        name="music",
        description="Access to all things related to music!",
        allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
        allowed_installs=app_commands.AppInstallationType(user=True)
    )
            
    @music_appcommand.command(
        name="topartist",
        description="View the most famous artists on various platforms!"
    )
    async def topartist(self, inter: discord.Interaction, platform: Literal["Spotify", "Billboard"], period: Literal["Daily", "Weekly", "Monthly"] = "Daily"):
        await inter.response.defer()
        
        service = MusicService(platform)
        chart_data = service.get_artist_chart(period)
        
        chart = ChartPage(chart_data)
        view = discord.ui.LayoutView(timeout=None)
        view.add_item(chart)
        
        await inter.followup.send(view=view)
            
    @music_appcommand.command(
        name="topsongs",
        description="View the hottest & the most popular songs!"
    )
    async def topsongs(self, inter:discord.Interaction, platform: SupportedPlatforms, period: Literal["Daily", "Weekly", "Monthly", "All Time"] = "Daily"):
        await inter.response.defer()
        
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))