import random

import discord
from discord import app_commands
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
            await ctx.send(f"`{user.display_name}` is 12\'11")
            return
            
        if foot == 6 and inches == 7:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/sixseven-six-seven-six-seve-67-gif-14143337669032958349)\n## SIX SEVENNNNNNNNNNNNNNNNNNNNNN")
            return
        elif foot == 6 and inches == 9:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/kiss-love-making-sex-gif-7161439495229090820)\n## 6969696969")
            return
        
        await ctx.send(f"`{user.display_name}` is {foot}\'{inches}")
        
    # for the funnies #2
    @commands.hybrid_command()
    async def dyk2(self, ctx:commands.Context):
        
        embed = discord.Embed(
            title="Did you know you can kick a person! CRAZY RIGHT?!?",
            color=discord.Color.blurple()
        )
        embed.set_image(url="https://i.ibb.co/F4Dnmb5h/Screenshot-2026-04-02-at-5-59-34-PM.png")
        
        await ctx.send(embed=embed)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="say",
        description="Say ANYTHING (this is false!)"
    )
    async def say(self, inter: discord.Interaction, message: str):
        await inter.response.send_message(message)

async def setup(bot: commands.Bot):
    await bot.add_cog(Misc(bot))