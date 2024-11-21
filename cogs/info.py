import discord
from discord.ext import commands

class Info(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Command()
    async def info(ctx):
        await ctx.send("`Owner: hero!`\n`Lead Developer: hero!`")

    @commands.Command()
    async def game(ctx):
        await ctx.send("<https://github.com/hero3806/skibidi-clicker>")