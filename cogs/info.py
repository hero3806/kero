import discord
from discord.ext import commands

class Info(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.command()
    async def info(self, ctx):
        await ctx.send("`Owner: hero!`\n`Lead Developer: hero!`")

    @commands.command()
    async def game(self, ctx):
        await ctx.send("<https://github.com/hero3806/skibidi-clicker>")
        
async def setup(bot):
    await bot.add_cog(Info(bot))