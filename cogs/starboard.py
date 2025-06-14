import traceback
import discord
from discord.ext import commands
import datetime

class Starboard(commands.Cog):
    """A cog for managing a starboard feature."""

    def __init__(self, client:commands.Bot):
        self.client = client
        self.skull_amount = 3
        
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction:discord.Reaction, user:discord.Member|discord.User):
        if user.bot: return
        if reaction.message.author.bot: return
        
        try:
            if reaction.emoji == '💀':  # Detect Emoji
                message = reaction.message
                for react in message.reactions: # Loop through reactions, check it its the right one
                    if react.emoji == '💀' and react.count == self.skull_amount: # Check the counting.
                        STARBOARD_CHANNEL = self.client.get_channel(1299434832232972309)
                        
                        embed=discord.Embed(
                            title=f"From: {message.author.display_name}",
                            description=message.content,
                            color=discord.Color.green()
                        )
                        
                        embed.set_author(
                            name=message.author.name,
                            icon_url=message.author.avatar.url
                        )
                        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
                        
                        if message.attachments:
                            embed.set_image(url=message.attachments[0].url)
                        
                        await STARBOARD_CHANNEL.send(
                            content="<@&1359545666099216575>",
                            embed=embed
                        )
        except Exception as e:
            print("ERROR IN starboard EVENT!", e)
            print("ERROR IN starboard EVENT!", traceback.format_exc())
            
    @commands.is_owner()
    @commands.command()
    async def set_skulls(self, ctx:commands.Context,amount:int):
        self.skull_amount = amount
        
        await ctx.send(f"skull amount = {amount}")

async def setup(bot):
    await bot.add_cog(Starboard(bot))