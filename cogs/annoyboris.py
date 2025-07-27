import discord
from discord.ext import commands
from discord.ext import tasks

class annoyboris(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.annoy.start()

    @tasks.loop(seconds=1)
    async def annoy(self):
        
        boris = self.client.get_user(1271890618250956831)
        
        await boris.create_dm()
        await boris.dm_channel.send("wsg")
        
        guilds = self.client.guilds
        
        for guild in guilds:
            await guild.channels[0].send(boris.mention + "yo")
        

async def setup(bot: commands.Bot):
    await bot.add_cog(annoyboris(bot))