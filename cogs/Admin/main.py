import os
import re
import traceback

import discord
from discord.ext import commands

class Admin(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.is_owner()
    @commands.command()
    async def update(self, ctx: commands.Context):
        categories = 0
        for filename in os.listdir("./cogs"):
            if filename.endswith(".py"):
                await self.client.reload_extension(f"cogs.{filename[:-3]}")
                categories += 1
                
        await ctx.send(f"Successfully reloaded {categories} cogs")
        
    @commands.is_owner()
    @commands.command()
    async def run(self, ctx:commands.Context,*,command:str):
        """Definitely didn't steal this from Albert"""
        try:
            local_scope = {
                "ctx": ctx,
                "bot": self.client,
                "discord": discord,
                "commands": commands,
                "self": self,
            }
            
            exec(
                f"async def __exec():\n"
                + "\n".join(f"    {line}" for line in command.splitlines()),
                local_scope,
            )
            
            result = await local_scope["__exec"]()
            if result:
                await ctx.send(f"Output: `{result}`")
        except Exception as e:
            error_text = "".join(traceback.format_exception(type(e), e, e.__traceback__))
            error_text = re.sub(r"shivanshverma", "skibidi", error_text, flags=re.IGNORECASE)
            print(e)
            if len(error_text) > 1990:
                error_text = error_text[:1990] + "..."
            await ctx.send(f"An error occurred:\n```py\n{error_text}```")

async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))