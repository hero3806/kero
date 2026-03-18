import random

import discord
from discord.ext import commands

class Misc(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
    
    @commands.command()
    async def say(self, ctx: commands.Context,*, msg:str):
        await ctx.message.delete()
        await ctx.send(msg)
        
    @commands.command()
    async def height(self, ctx:commands.Context, user:discord.Member):
        foot = random.randint(1,7)
        inches = random.randint(0,11)
        
        if user.name == self.client.user.name:
            await ctx.send(f"`{user.display_name}` is {12}\'{11}n## SIX SEVENNNNNNNNNNNNNNNNNNNNNN")
            return
            
        if foot == 6 and inches == 7:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/sixseven-six-seven-six-seve-67-gif-14143337669032958349)\n## SIX SEVENNNNNNNNNNNNNNNNNNNNNN")
            return
        elif foot == 6 and inches == 9:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/kiss-love-making-sex-gif-7161439495229090820)\n## 6969696969")
            return
        
        await ctx.send(f"`{user.display_name}` is {foot}\'{inches}")

async def setup(bot: commands.Bot):
    await bot.add_cog(Misc(bot))