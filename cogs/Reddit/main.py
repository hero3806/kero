import discord
from discord.ext import commands

from .posts import Posts

class Reddit(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.is_owner()
    @commands.command()
    async def reddit(self, ctx: commands.Context, subreddit: str, post_amount: int = 10):
        
        builder = Posts(subreddit)
        posts = builder.get_posts(post_amount)
        
        embed = builder.render_embed(posts)
        
        
        return

async def setup(bot: commands.Bot):
    await bot.add_cog(Reddit(bot))