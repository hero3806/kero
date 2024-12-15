import asyncio
from functools import partial
import discord.opus
import discord
import traceback
from yt_dlp import YoutubeDL
from discord.ext import commands
from discord import FFmpegPCMAudio
from discord.utils import get

queues = {}
opus_path = "/opt/homebrew/Cellar/opus/1.5.2/lib/libopus.dylib" #'/usr/local/opt/opus/lib/libopus.dylib'

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    def is_connected(self, ctx):
        voice_client = get(self.client.voice_clients, guild=ctx.guild)
        return voice_client and voice_client.is_connected()
            
    
    def after_song(self, ctx:commands.Context, ydl,vc_client,FFMPEG_OPTIONS):
        try:
            guild_id = str(ctx.guild.id)
            if guild_id in queues and len(queues[guild_id]) > 0:
                print("SKIBID TOILET")
                info = queues[guild_id].pop(0)
                URL = info['url']
                vc_client.play(
                    FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS),
                    after=lambda e: asyncio.run_coroutine_threadsafe(
                        self.song_finished(ctx, ydl, vc_client, FFMPEG_OPTIONS), self.client.loop
                    )
                )
                embed = discord.Embed(
                    title=f"<:cdplay:1317455270913507348> **Now Playing:** {info.get('title', None)}",
                    url=info.get('webpage_url', None),
                    description=f"Played by: {ctx.author.name.replace('#0', '')}",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.set_thumbnail(url=info.get('thumbnail', None))
                future = asyncio.run_coroutine_threadsafe(ctx.send(embed=embed), self.client.loop)
                future.result()
            else:
                print(f"No more songs in the queue for guild {guild_id}.")
                return
        except Exception as e:
            print(f"ERROR FOUND!: {e}")
            
    def song_finished(self, ctx, ydl, vc_client, FFMPEG_OPTIONS):
        asyncio.run_coroutine_threadsafe(
            self.after_song(ctx, ydl, vc_client, FFMPEG_OPTIONS), self.client.loop
        )
        
    @commands.command()
    async def join(self, ctx:discord.Message):
        try:
            if not discord.opus.is_loaded():
                # the 'opus' library here is opus.dll on windows
                # or libopus.so on linux in the current directory
                # you should replace this with the location the
                # opus library is located in and with the proper filename.
                # note that on windows this DLL is automatically provided for you
                discord.opus.load_opus(opus_path)
            voice_ch = ctx.author.voice.channel

            if voice_ch:
                await voice_ch.connect()
                await ctx.send(embed=discord.Embed(
                    title="**Joined VC!**",
                    description="**Use \"?Play\" to play music!**",
                    color=discord.Colour.blurple()
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title="**You are not in a voice channel!**",
                    description="You need to join a voice channel for it to work!",
                    color=discord.Colour.red()
                ))
        except Exception as e:
            print(f"ERROR FOUND!: {e}")

    @commands.command()
    async def play(self, ctx:commands.Context,*, link:str):
        try:
            guild_id = str(ctx.guild.id)
            if guild_id not in queues:
                queues[guild_id] = []
            if not discord.opus.is_loaded():
                # the 'opus' library here is opus.dll on windows
                # or libopus.so on linux in the current directory
                # you should replace this with the location the
                # opus library is located in and with the proper filename.
                # note that on windows this DLL is automatically provided for you
                discord.opus.load_opus(opus_path)
            YDL_OPTIONS = {
                'format': 'bestaudio/best',
                'extractaudio': True,
                'noplaylist': True,
                'keepvideo': False,
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '320'
                }]
            }
            FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
            
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            vc_ch = ctx.author.voice.channel
            
            if not vc_client or not self.is_connected(ctx):
                vc_client = await vc_ch.connect()
                
            with YoutubeDL(YDL_OPTIONS) as ydl:
                if link.startswith("https://youtube.com/watch?v=") or link.startswith("https://youtu.be"):
                    info = ydl.extract_info(link, download=False)
                else:
                    info = ydl.extract_info(f"ytsearch:{link}", download=False)['entries'][0]
            if not vc_client.is_playing():
                URL = info['url']
                vc_client.play(
                    FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS)
                    ,after=lambda e: asyncio.run_coroutine_threadsafe(
                        self.song_finished(ctx, ydl, vc_client, FFMPEG_OPTIONS), self.client.loop
                    )
                )
                vc_client.is_playing()
                
                vidID= str(info.get('webpage_url', None)).split("watch?v=")[1].split("&")[0]
                
                embed=discord.Embed(
                    title=f"<:cdplay:1317455270913507348> **Now Playing:** {info.get('title', None)}",
                    url=str(info.get('webpage_url', None)),
                    description=f"Played by: {ctx.author.name.replace("#0", "")}",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.set_thumbnail(url=f"https://img.youtube.com/vi/{vidID}/0.jpg".format(videoID=vidID))
                await ctx.send(embed=embed)
            else:
                queues[guild_id].append(info)
                embed=discord.Embed(
                    title=f"Added {info.get('title', None)} to the Queue.",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.set_thumbnail(url=info.get('thumbnail', None))
                await ctx.send(embed=embed)
                return
            
        except Exception as e:
            print("ERROR FOUND!:", traceback.format_exc())
            
    @commands.command()
    async def stop(self, ctx:commands.Context):
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        
        if vc_client.is_playing():
            vc_client.stop()
            await ctx.send(embed=discord.Embed(
                title="Stopping Current Music!",
                description="**Use \"?play (url)\" to play music!**",
                color=discord.Color.from_rgb(38, 40, 43)
            ))
        else:
            await ctx.send(embed=discord.Embed(
                title=":x: No song playing!",
                description="**Use \"?play (url)\" to play music!**",
                color=discord.Color.red()
            ))
            
    @commands.command()
    async def queue(self, ctx:commands.Context):
        guild_id = str(ctx.guild.id)
        
        embed=discord.Embed(
            title="Current Queue:",
            color=discord.Color.green()
        )
        
        change=embed.add_field(
            name=f"__Queue:__",
            value="",
            inline=False
        )
        if guild_id in queues and len(queues[guild_id]) >0:
            for i,info in enumerate(queues[guild_id], start=1):
                try:
                    embed.add_field(name="",value=f"({i}). [{info.get('title', 'Unknown Title')}]({info['webpage_url']}) By {info['uploader']}", inline=False)
                except KeyError:
                    embed.add_field(name=f"({i}). **Unknown Title**", value="Details missing.", inline=False) 
            await ctx.send(embed=embed)
            
        else:
            await ctx.send("Queue is Empty! Use the ?play command to add songs to the queue!")
        
        
            
    @commands.command()
    async def disconnect(self,ctx:commands.Context):
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        vc_client.stop()
        await vc_client.disconnect()
            
            
async def setup(bot):
    await bot.add_cog(Music(bot))