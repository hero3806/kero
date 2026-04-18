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
        for command_dir_name in os.listdir("./cogs"):
            if command_dir_name == "__pycache__": continue
            
            for filename in os.listdir(os.path.join("./cogs", command_dir_name)):
                if filename == "main.py":
                    await self.client.load_extension(f"cogs.{command_dir_name}.{filename[:-3]}")
                    categories += 1
                
        await ctx.send(f"Successfully reloaded {categories} cogs")
        
    @commands.is_owner()
    @commands.command()
    async def stfu(self, ctx:commands.Context):
        try:
            await ctx.send("Shutting down")
            print("[KERO] Shutting down")
            await self.client.close()
        except:
            print("EnvironmentError")
            self.client.clear()
    
    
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
            
    @commands.is_owner()
    @commands.command()
    async def sync(self, ctx: commands.Context):
        try:
            synced = await self.client.tree.sync()
            
            print(f"[KERO] Synced {len(synced)} global commands")
            await ctx.send(f"Synced {len(synced)} global commands")
            
            for c in await self.client.tree.fetch_commands():
                print(f"{c.name} contexts: {c.allowed_contexts}")
                
        except Exception as e:
            print(f"[KERO] Sync error: {repr(e)}")

async def setup(bot: commands.Bot):
    await bot.add_cog(Admin(bot))