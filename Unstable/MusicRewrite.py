import asyncio
from collections import defaultdict
import datetime
import logging
import traceback
import discord
import discord.opus
from discord.utils import get
from discord.ext import commands
from yt_dlp import YoutubeDL

# RECREATING THE MUSIC SYSTEM IS HARDER THAN MY DICK

class Music(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        self.queue = defaultdict(list)
        self.FFMPEG_OPTIONS = {
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
            'options': '-vn',
        }
        
        self.YDL_OPTIONS = {
            'format': 'bestaudio[ext=webm]/bestaudio/best',
            'noplaylist': True,
            'quiet': True,
            'skip_download': True,
            'no_warnings': True,
            'extract_flat': False,
            'concurrent-fragments': 16,
            'geo_bypass': True,
            'socket_timeout': 5,
            'source_address': '0.0.0.0',
            'retries': 3,
            'cachedir': False,
            'default_search': 'ytsearch',
            #'cookiefile': 'cookies.txt'
        }
        
    def is_connected(self, ctx: commands.Context) -> bool:
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        return vc_client and vc_client.is_connected()
    
    
    
    def format_duration(self, seconds):
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            return f"{hours}:{minutes:02}:{seconds:02}"
        return f"{minutes}:{seconds:02}"
    
    def search_yt(self,searchquery:str):
        loop = asyncio.get_event_loop()
        return loop.run_in_executor(None, self._blocking_yt_search, searchquery)

    
    def _blocking_yt_search(self, searchquery: str):
        results = []
        try:
            with YoutubeDL(self.YDL_OPTIONS) as ydl:
                YT_REGEX = [
                    "youtube.com/watch?v=",
                    "https://www.youtube.com/shorts",
                    "youtu.be/"
                ]
                if any(yt_link in searchquery for yt_link in YT_REGEX):
                    info = ydl.extract_info(searchquery, download=False)
                else:
                    info = ydl.extract_info(f"ytsearch:{searchquery}", download=False)
                if 'entries' in info and info['entries']:
                    results.append(info['entries'][0])
                else:
                    results.append(info)
        except Exception as e:
            logging.error(f"Error during search: {e}")
            traceback.print_exc()
        return results
    
    def preload_url(self, song_info):
        try:
            with YoutubeDL(self.YDL_OPTIONS) as ydl:
                info = ydl.extract_info(song_info['webpage_url'], download=False)
                song_info['url'] = info.get('url')
        except Exception as e:
            logging.error(f"Error preloading stream URL: {e}")

    async def _async_preload(self, song_info):
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.preload_url, song_info)
        
    async def start_playing(self, ctx:commands.Context, vc_client : discord.VoiceClient, guild_id, msg):
        if not self.queue[guild_id]:
            await ctx.send("The queue has been completed! Do $p or $play to play more music!")
            await vc_client.disconnect()
            return

        info = self.queue[guild_id][0]

        URL = info['url']

        if not URL:
            await msg.edit(content="No playable audio stream found for this video.")
            return
        
        def after_playing(error):
            if error:
                print("Error:", error)
            self.queue[guild_id].pop(0)
            fut = self.start_playing(ctx, vc_client, guild_id, msg)
            asyncio.run_coroutine_threadsafe(fut, self.client.loop)

        vc_client.play(
            discord.FFmpegOpusAudio(
                URL,
                executable="ffmpeg",
                before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5 -protocol_whitelist file,http,https,tcp,tls,crypto",
                options="-vn"
            ),
            after=after_playing
        )
        
        if len(self.queue[guild_id]) > 1:
            next_info = self.queue[guild_id][1]
            if 'url' not in next_info:
                asyncio.create_task(self._async_preload(next_info))
        
        embed=discord.Embed(
            title=f"Now Playing: {info.get('title', None)}",
            url=str(info.get('webpage_url', None)),
            description=f"By: {info.get('uploader', 'Unknown Creator')}\n`{self.format_duration(info.get('duration', 0))}`",
            color=discord.Colour.from_rgb(224, 200, 255)
        )
        
        embed.set_author(
            name=ctx.author.display_name,
            icon_url=ctx.author.avatar.url
        )
        
        embed.set_thumbnail(url=info['thumbnail'])
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        await msg.edit(content="", embed=embed)

    @commands.command(name="play", aliases=["p"])
    async def play(self, ctx:commands.Context,*, query:str):
        try:
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            vc_channel = ctx.author.voice.channel

            msg = await ctx.send("🔍Downloading Audio...")

            if not vc_client or not self.is_connected(ctx):
                vc_client = await vc_channel.connect()
            
            # Queue initilization    
            guild_id = str(ctx.guild.id)
            if guild_id not in self.queue:
                self.queue[guild_id] = []
                
            # Get search results
            search_results = await self.search_yt(query)
            
                
            if not search_results:
                await msg.edit(content="No results found for that query.")
                return
            
            if self.queue[guild_id]:
                self.queue[guild_id].append(search_results[0])
                await msg.edit(content=":white_check_mark: Added to the queue")
            else:
                self.queue[guild_id].append(search_results[0])
                await self.start_playing(ctx, vc_client, guild_id, msg)
            
        except Exception as e:
            print(e)
            traceback.format_exc()
            
    @commands.command(name="stop", aliases=["s"])
    async def stop(self, ctx:commands.Context):
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        
        self.queue[str(ctx.guild.id)].clear()
        vc_client.stop()
        
        await ctx.send("🛑 Stopped all music!")
        
    @commands.command(name="disconnect", aliases=["leave", "l"])
    async def leave(self, ctx:commands.Context):
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        
        await vc_client.disconnect()
        
    @commands.command()
    async def skip(self, ctx):
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        if vc_client and vc_client.is_playing():
            vc_client.stop()
            
    @commands.command(name="queue", aliases=["q"])
    async def queues(self, ctx:commands.Context):
        guild_id = str(ctx.guild.id)
        embed = discord.Embed(
            title="Song Queue",
            description="Want to play more songs? Use `$play <query>` or `$p <query>` to play more music! <:silly:1352921704376045638>",
            color=discord.Colour.from_rgb(224, 200, 255)
        )

        if not self.queue[guild_id]:
            await ctx.send("Queue is empty!")
            return

        description = ""
        for index, info in enumerate(self.queue[guild_id], start=1):
            prefix = "▶️ Now Playing" if index == 1 else f"`{index}.`"
            description += f"{prefix} {info.get('title', 'Music Title')} - `{self.format_duration(info.get('duration', 0))}`\n"
            
        embed.add_field(
            name="Song List:",
            value=description
        )
        
        await ctx.send(embed=embed)

        

async def setup(bot:commands.Bot):
    await bot.add_cog(Music(bot))