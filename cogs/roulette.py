import random
import discord
from discord.ext import commands
from imports.resourcefinder import Resource

class Roulette(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @commands.hybrid_command(
        name="roulette",
        description="Russian Roulette, PLAY AT YOUR OWN RISK LMFAO"
    )
    async def roulette(self, ctx:commands.Context):
        genre = random.choice(["Timeless", "Somebody that i used to know"])
        video = random.choice(["Timeless", "Timeless but worse"]) if genre == "Timeless" else random.choice(["anxiety", "betteranxiety"])
        
        path = Resource.get_video(video)
        
        file = discord.File(path, filename=path.split("/")[-1])
        await ctx.send(f"# Good luck... You'll need it.\n`Now playing: {genre}`", file=file)
        
async def setup(bot):
    await bot.add_cog(Roulette(bot))