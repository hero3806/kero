import asyncio
import discord
from discord.ext import commands

class ChatRevive(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @commands.command()
    async def chatRevive(self, ctx, time:int, isActivated:bool):
        await ctx.message.delete()
        if isActivated:
            await ctx.send(embed=discord.Embed(
            title=":white_check_mark: Chat Reviving Activated!",
            color=discord.Colour.green()
        ))
        else:
            await ctx.send(embed=discord.Embed(
            title=":x: Chat Reviving has been set to False!",
            color=discord.Colour.red()
        ))

        channel = ctx.channel
        while isActivated:
            async for message in channel.history(limit = 1):
                past_message = message.created_at
            await asyncio.sleep(time)
            async for message in channel.history(limit = 1):
                new_message = message.created_at
            if past_message == new_message:
                channel = self.client.get_channel(1290743571594346509)
                await channel.send("<@&1291141108407210066> ITS WAKEY WAKEY TIME")
                
async def setup(bot):
    await bot.add_cog(ChatRevive(bot))