import os
import re
import traceback

import discord
from discord.ext import commands

class Admin(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
    
    def get_base_dir(self):
        return os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

    async def generate(self):
        base_dir = self.get_base_dir()
        file_path = os.path.join(base_dir, "structs", "emojis.py")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, "w") as f:
            f.write("from enum import Enum\n\n")
            f.write("class Emojis(str, Enum):\n")
            emojis = await self.client.fetch_application_emojis()
            for emoji in emojis:
                f.write(f"    {emoji.name.upper()} = '{str(emoji)}'\n")
                
    @commands.is_owner()
    @commands.command()
    async def generate_emojis(self, ctx:commands.Context):
        await self.generate()
        await ctx.send("Succesfully generated.")
    
    @commands.is_owner()
    @commands.command()
    async def update(self, ctx: commands.Context):
        categories = 0
        base_dir = os.path.join(self.get_base_dir(), "cogs")
        
        for command_dir_name in os.listdir(base_dir):
            if command_dir_name == "__pycache__":
                continue

            command_dir = os.path.join(base_dir, command_dir_name)

            for filename in os.listdir(command_dir):
                if (
                    not filename.endswith(".py") or 
                    filename == "__init__.py" or
                    filename != "main.py"
                ):
                    continue

                extension = f"cogs.{command_dir_name}.main"

                try:
                    if extension in self.client.extensions:
                        await self.client.reload_extension(extension)
                    else:
                        await self.client.load_extension(extension)
                    categories += 1
                except Exception as e:
                    print(f"Failed to load {extension}: {e}")
                    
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