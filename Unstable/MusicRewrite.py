from collections import defaultdict
import logging
import discord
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
            'format': 'bestaudio[filesize<50M]/bestaudio/best',
            'noplaylist': False,
            'concurrent-fragments': 16,
            'extractaudio': True,
            'keepvideo': False,
            'geo_bypass': True,
            'throttled-rate': None,
            'socket_timeout': 5,
            'source_address': '0.0.0.0',
        }
        
    async def search_yt(self,searchquery:str):
        results = []
        try:
            with YoutubeDL(self.YDL_OPTIONS) as ydl:
                info = ydl.extract_info(f"ytsearch:{searchquery}", download=False)
                if 'entries' in info and info['entries']:
                    results.append(info['entries'][0])
        except Exception as e:
            logging.error(f"Error during batch search: {e}")
        return results

        
    @commands.command(name="play", aliases=["p"])
    async def play(self, ctx:commands.Context, query:str):
        info = self.search_yt(query)
        
            
        

async def setup(bot:commands.Bot):
    await bot.add_cog(Music(bot))