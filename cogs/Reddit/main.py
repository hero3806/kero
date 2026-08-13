from pprint import pprint
from typing import Literal

import discord
from discord import app_commands
from discord.ext import commands

from .posts import Posts
from .layout import Layout

class Reddit(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.command()
    async def reddit(self, ctx: commands.Context, subreddit: str, post_amount: int = 10, is_nsfw: bool = False, filter: str = "hot"):
        builder = Posts(subreddit)
        posts = await builder.get_posts(post_amount, filter, is_nsfw)
        view = Layout(posts)
        await view.render_embed(posts[0])
        
        await ctx.send(
            content=" ",
            view=view
        )
    
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="reddit2",
        description="Show Reddit posts!" 
    )
    async def slashreddit(
        self, 
        inter:discord.Interaction,
        subreddit: str, 
        post_amount: int = 10, 
        filter: Literal["hot", "new", "top"] = "hot", 
        is_nsfw: bool = False
    ):
        await inter.response.defer(thinking=True)
        
        builder = Posts(subreddit)
        posts = await builder.get_posts(post_amount, filter, is_nsfw)
        view = Layout(posts)
        await view.render_embed(posts[0])
        
        await inter.followup.send(
            content=" ",
            view=view,
            is_nsfw=True
        )
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Reddit(bot))