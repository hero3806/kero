from discord.ext import commands

class Info(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.command()
    async def info(self, ctx: commands.Context):
        """Credits of the people"""
        await ctx.message.delete()
        await ctx.send("`Owner: hero!`\n`Lead Developer: hero!`")

    @commands.command()
    async def game(self, ctx):
        """download skibidi clicker"""
        await ctx.message.delete()
        await ctx.send("<https://github.com/hero3806/skibidi-clicker>")
        
    @commands.command()
    async def shutdown(self,ctx):
        """Deprecated."""
        if ctx.message.author.id == 725371378517147668: #replace OWNERID with your user id
            print("shutdown")
        try:
            await self.bot.logout()
        except:
            print("EnvironmentError")
            self.bot.clear()
        else:
            await ctx.send("You do not own this bot!")
        
async def setup(bot):
    await bot.add_cog(Info(bot))