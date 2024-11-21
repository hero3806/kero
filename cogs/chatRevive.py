import asyncio
import discord
from main import client
from discord.ext import commands

class ChatRevive(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Command()
    async def chatRevive(ctx, time:int, isActivated:bool):
        await ctx.message.delete()
        if isActivated:
            await ctx.send(embed=discord.Embed(
            title=":white_check_mark: Chat Reviving Activated!",
            color=discord.Color.green()
        ))
        else:
            await ctx.send(embed=discord.Embed(
            title=":x: Chat Reviving has been set to False!",
            color=discord.Color.red()
        ))

        channel = ctx.channel
        while isActivated:
            async for message in channel.history(limit = 1):
                past_message = message.created_at
            await asyncio.sleep(time)
            async for message in channel.history(limit = 1):
                new_message = message.created_at
            if past_message == new_message:
                channel = client.get_channel(1290743571594346509)
                await channel.send("<@&1291141108407210066> ITS WAKEY WAKEY TIME")