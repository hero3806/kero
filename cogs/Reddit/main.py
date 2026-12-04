from pprint import pprint
from typing import Literal

import discord
from discord import app_commands
from discord.ext import commands

from .posts import Posts
from .container import Container

class Reddit(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.command()
    async def reddit(self, ctx: commands.Context, subreddit: str, post_amount: int = 10, is_nsfw: bool = False, filter: str = "hot"):
        builder = Posts(subreddit)

        try:
            posts = await builder.get_posts(
                post_amount,
                filter,
                is_nsfw
            )

            if not posts:
                await ctx.send("Couldn't retrieve any Reddit posts.")
                return

            view = discord.ui.LayoutView()
            container = Container(posts)
            view.add_item(container)

            await ctx.send(
                content=" ",
                view=view
            )

        finally:
            await builder.close()
            
            
    @app_commands.allowed_contexts(
        guilds=True,
        dms=True,
        private_channels=True
    )
    @app_commands.user_install()
    @app_commands.command(
        name="reddit2",
        description="Show Reddit posts!"
    )
    async def slashreddit(
        self,
        inter: discord.Interaction,
        subreddit: str,
        post_amount: int = 10,
        filter: Literal["hot", "new", "top"] = "hot",
        is_nsfw: bool = False
    ):
        await inter.response.defer(thinking=True)

        builder = Posts(subreddit)

        try:
            posts = await builder.get_posts(
                post_amount,
                filter,
                is_nsfw
            )

            if not posts:
                await inter.followup.send("Couldn't retrieve any Reddit posts.")
                return

            view = discord.ui.LayoutView()
            container = Container(posts)
            view.add_item(container)

            await inter.followup.send(
                content=" ",
                view=view
            )

        finally:
            await builder.close()

async def setup(bot: commands.Bot):
    await bot.add_cog(Reddit(bot))