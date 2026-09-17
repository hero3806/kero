import discord
from discord.ext import commands

from discord import app_commands

from structs.bot import Kero

class LastFM(commands.Cog):
    def __init__(self, client: Kero):
        self.client = client
    
    lastfm_appcommand = app_commands.Group(
        name="lastfm",
        description="Show off your scrobbles and plays of your favourite songs!",
        allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
        allowed_installs=app_commands.AppInstallationType(user=True)
    )
    
    @lastfm_appcommand.command(
        name="login",
        description="You will need to login every 3 months because of Spotify Changes."
    )
    async def login(self, inter: discord.Interaction):
        await inter.response.defer()
        
        

async def setup(bot: Kero):
    await bot.add_cog(LastFM(bot))