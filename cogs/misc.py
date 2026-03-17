import discord
from discord.ext import commands

class Misc(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client


    
    @commands.command()
    async def say(self, ctx: commands.Context,*, msg:str):
        await ctx.message.delete()
        await ctx.send(msg)

async def setup(bot: commands.Bot):
    await bot.add_cog(Misc(bot))