import discord.opus
import discord
import traceback
from yt_dlp import YoutubeDL
from discord.ext import commands
from discord import FFmpegPCMAudio
from discord.utils import get

players = {}
queues = {}
opus_path = "/opt/homebrew/Cellar/opus/1.5.2/lib/libopus.dylib" #'/usr/local/opt/opus/lib/libopus.dylib'

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    def is_connected(self, ctx):
        voice_client = get(self.client.voice_clients, guild=ctx.guild)
        return voice_client and voice_client.is_connected()
        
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
    async def play(self, ctx:discord.Message,*, link:str):
        try:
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
            if not vc_client.is_playing():
                with YoutubeDL(YDL_OPTIONS) as ydl:
                    info = ydl.extract_info(link, download=False)
                    URL = info['url']
                    vc_client.play(FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS))
                    vc_client.is_playing()
                    embed=discord.Embed(
                        title="Now Player: "
                    )
            else:
                await ctx.send("Already playing song")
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
            
            
        
    
async def setup(bot):
    await bot.add_cog(Music(bot))