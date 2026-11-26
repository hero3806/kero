from typing import Literal

import discord
from discord import app_commands
from discord.ext import commands

from .service import MusicService
from .chart import ChartPage

class Music(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.service = MusicService()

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
        try:
            await inter.response.defer()
            chart_data = self.service.get_artist_data(platform, period)
            
            chart = ChartPage(chart_data)
            view = discord.ui.LayoutView(timeout=None)
            view.add_item(chart)
            
            await inter.followup.send(view=view)
        except Exception as e:
            print(e)
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))