from yt_dlp import YoutubeDL
import discord
from discord.ext import commands
from discord import FFmpegPCMAudio

players = {}
queues = {}

class Music(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @commands.command()
    async def join(self, ctx:discord.Message):
        try:
            voice_ch = ctx.author.voice.channel

            if voice_ch:
                await voice_ch.connect()
                await ctx.send(embed=discord.Embed(
                    title="**Joined VC!**",
                    description="**Use \"?Play\" to play music!**",
                    color=discord.Color.blurple()
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title="**You are not in a voice channel!**",
                    description="You need to join a voice channel for it to work!",
                    color=discord.Color.red()
                ))
        except Exception as e:
            print(f"ERROR FOUND!: {e}")

    @commands.command()
    async def play(self, ctx:discord.Message, link):
        try:
            YDL_OPTIONS = {'format': 'bestaudio', 'noplaylist':'True'}
            FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
            vc_ch = ctx.author.voice.channel
            vc_client = await vc_ch.connect()
            if not vc_client.is_playing():
                with YoutubeDL(YDL_OPTIONS) as ydl:
                    info = ydl.extract_info(link, download=False)
                URL = info['formats'][0]['url']
                vc_client.play(FFmpegPCMAudio(URL, **FFMPEG_OPTIONS))
                vc_client.is_playing()
            else:
                await ctx.send("Already playing song")
                return
        except Exception as e:
            print(f"ERROR FOUND!: {e}")
        
    
async def setup(bot):
    await bot.add_cog(Music(bot))