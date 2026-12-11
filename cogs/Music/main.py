from io import BytesIO
from typing import Literal

from PIL import Image
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

from structs.bot import Kero
from structs.messages import Messages

from .service import MusicService, SupportedPlatforms
from .chart import ChartPage

from .containers import SpotifyActivityContainer

class Music(commands.Cog):
    def __init__(self, client: Kero):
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

    @music_appcommand.command(
        name="np",
        description="Show what you're currently listening to!"
    )
    async def nowplaying(self, inter: discord.Interaction, user: discord.User | None = None):
        try:
            user = user or inter.user
            
            member = None

            for guild in self.client.guilds:
                member = guild.get_member(user.id)

                if member is None:
                    try:
                        member = await guild.fetch_member(user.id)
                    except discord.NotFound:
                        continue
                    except discord.Forbidden:
                        continue

                break
                
            if not member:
                return await inter.response.send_message(
                    embed=Messages.error(description="This is because you aren't in a shared server with the bot! You can join [this](https://discord.gg/mKQsBJdZUU) server to make this command work.", title="unable to fetch")
                )
            
            spotify = discord.utils.find(
                lambda activity: isinstance(activity, discord.Spotify),
                member.activities
            )
            
            if spotify is None:
                return await inter.response.send_message(
                    embed=Messages.error(
                        description=f"{user.mention} isn't listening to Spotify!",
                        title="Nothing playing"
                    )
                )
                
            await inter.response.defer()

            accent_color = await self.client.color_extractor.get_color(spotify.album_cover_url)
            
            container = SpotifyActivityContainer(
                song_title=spotify.title,
                artists=spotify.artists,
                start_time=int(spotify.start.timestamp() * 1000),
                duration=int(spotify.duration.total_seconds() * 1000),
                album_image_url=spotify.album_cover_url,
                accent_color=accent_color
            )
            
            view = discord.ui.LayoutView()
            view.add_item(container)
            
            await inter.followup.send(view=view)
        
        except Exception as e:
            print(e)
        
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Music(bot))