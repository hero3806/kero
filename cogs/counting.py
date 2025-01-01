from collections import defaultdict
import json
import os
import re
import discord
from discord.ext import commands

class Counting(commands.Cog):
    """Set a channel to be used for counting numbers."""
    def __init__(self, client: commands.Bot):
        self.client = client
        
    def load_json(self, file):
        os.makedirs(os.path.dirname(file), exist_ok=True)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    counts = json.load(f)
            else:
                counts = {}
        except json.JSONDecodeError:
            counts = {}
            
        return counts
    
    def dump_json(self, file, dict):
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)
            
            
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        
        guild = message.guild
        guild_id = str(guild.id)
        channel_id = message.channel.id
        file=f"serverSetting/{guild_id}({guild.name})/counts.json"
        
        count = self.load_json(file)
        if guild_id in count and channel_id == count[guild_id].get("channel_id"):
            if "counts" not in count[guild_id]:
                count[guild_id]["counts"] = 0
                self.dump_json(file, count)
                
            channel = self.client.get_channel(channel_id)
            match = re.match(r"^\s*(\d+|[\d\.\+\-\*/\(\)\s]+)\s*$", message.content)
            embed=discord.Embed(
                title=":x: **WRONG NUMBER SENT!!**",
                description="Resetting back to 0",
                color=discord.Color.red()
            )
            if match:
                expression = match.group(1)
                try:
                    if expression.isdigit():
                        result = int(expression)
                    else:
                        result = eval(expression, {"__builtins__": None}, {})
                    if result == (count[guild_id]["counts"] + 1):
                        count[guild_id]["counts"] += 1
                        self.dump_json(file, count)
                        await message.add_reaction("✅")
                    else:
                        count[guild_id]["counts"] = 0
                        self.dump_json(file, count)
                        await message.add_reaction("❌")
                        await channel.send(embed=embed)
                        
                except Exception as e:
                    await message.channel.send(f"Invalid math expression! {e}")
        
    @commands.command()
    async def setchannel(self,ctx:commands.Context):
        """Sets a channel up for counting."""
        guild_id = str(ctx.guild.id)
        channel_id = ctx.channel.id
        file=f"serverSetting/{guild_id}({ctx.guild.name})/counts.json"
        
        counts = self.load_json(file)
        
        if guild_id not in counts:
            counts[guild_id] = {"channel_id": None, "counts": 0}
            
        counts[guild_id]["channel_id"] = channel_id
        
        self.dump_json(file, counts)
        
        await ctx.send(embed=discord.Embed(
            description=":white_check_mark: Succesfully set Counting Channel!",
            color=discord.Color.from_rgb(38, 40, 43)
        ))
        
    
        
        
        
    

async def setup(bot):
    await bot.add_cog(Counting(bot))