import discord

class Banned(discord.Cog):
    def __init__(self, client: discord.Client):
        self.client = client
        self.channel = client.get_channel(1372606558999150632)
        
    
    
async def setup(bot):
    await bot.add_cog(Banned(bot))