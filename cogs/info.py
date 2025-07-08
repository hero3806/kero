from discord.ext import commands

class Info(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.command()
    async def info(self, ctx: commands.Context):
        """Credits of the people"""
        await ctx.message.delete()
        await ctx.send("`Owner: hero!`\n`Lead Developer: hero!\nManager: botsayswelcome")

    @commands.command()
    async def game(self, ctx):
        """download skibidi clicker"""
        await ctx.message.delete()
        await ctx.send("<https://github.com/hero3806/skibidi-clicker>")
    
    @commands.is_owner()
    @commands.command()
    async def shutdown(self,ctx:commands.Context):
        """Shutsdown the bot"""
        try:
            await self.client.close()
            print("Shut down the bot.")
        except:
            print("EnvironmentError")
            self.client.clear()
        
async def setup(bot):
    await bot.add_cog(Info(bot))