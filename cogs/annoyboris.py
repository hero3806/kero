import discord
from discord.ext import commands

class annoyboris(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        if message.author.id != 1271890618250956831: return
        
        cog = self.client.get_cog("Insults")
        
        for i in range(4):
            insult = await cog.get_insult()
            await message.reply(insult)

async def setup(bot: commands.Bot):
    await bot.add_cog(annoyboris(bot))