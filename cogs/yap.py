import random
import discord
from discord.ext import commands

class Yap(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        
        if random.random() < 0.1:
            responses = [
                "ok",
                "ts pmo",
                "idc",
                "what",
                "yay",
                "W",
                "L",
                "THATS SO COOL",
                ",p skibidi toilet\n.",
                ".",
                "you're not him lil bro",
                "stfu"
            ]
            
            await message.reply(random.choice(responses))
            

async def setup(bot: commands.Bot):
    await bot.add_cog(Yap(bot))