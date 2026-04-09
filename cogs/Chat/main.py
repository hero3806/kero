import discord
from discord.ext import commands

from .queue import Queue
from .server import Server
from .talker import Talker

class Chat(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
            
    @commands.Cog.listener()
    async def on_message(self, msg:discord.Message):
        if msg.author.bot: return
        
        if Queue.get_connection(msg.channel.id):
            connected_channel_id = Queue.get_connection(msg.channel.id)
            connected_channel = self.client.get_channel(connected_channel_id)
            
            await connected_channel.send(f"{msg.author.display_name}: {msg.content}")
    
    @commands.command(aliases=["t"])
    async def talk(self, ctx:commands.Context):
        msg = await ctx.send("Connecting!")
        talker = Talker(ctx.channel, self.client)
        
        talker.add_to_queue()
        channel = await talker.find_server()
        
        if Queue.get_connection(ctx.channel.id):
            await msg.edit(content="Successfully connected!")
            return

        if channel:
            success = channel.connect()
            
            if success:
                await msg.edit(content="Successfully connected!")
            else:
                await msg.edit(content="An error occured.")
    
        else:
            await msg.edit(content="No server found.")
        
    @commands.command(aliases=["s"])
    async def stop(self, ctx:commands.Context):
        channel_id = ctx.channel.id
        
        connected_channel_id = Queue.get_connection(channel_id)
        if connected_channel_id:
            
            server = Server(channel_id, connected_channel_id, self.client)
            
            success = server.stop()
            if success:
                connected_channel = self.client.get_channel(connected_channel_id)
                await ctx.send("Successfully stopped!")
                await connected_channel.send("`The other side has stopped the conversation.`")
                
            else:
                await ctx.send("An error occured while stopping.")
        else:
            ctx.send("There's no current connection!")
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Chat(bot))