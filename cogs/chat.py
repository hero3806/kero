import asyncio

import discord
from discord.ext import commands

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
    
class Queue:
    queue: list[int] = []
    connections = {}

    @classmethod
    def add(cls, value: int):
        cls.queue.append(value)

    @classmethod
    def remove(cls, searching: int):
        if searching in cls.queue:
            cls.queue.remove(searching)
            
            
            
    @classmethod
    def new_connection(cls, ch1_id:int, ch2_id:int):
        cls.connections[ch1_id] = ch2_id
        cls.connections[ch2_id] = ch1_id
        
    @classmethod
    def get_connection(cls, channel_id : int):
        return cls.connections.get(channel_id, None)
    
    @classmethod
    def remove_connection(cls, channel_id : int):
        connected_channel_id = cls.get_connection(channel_id)
            
        cls.connections.pop(channel_id)
        if connected_channel_id:
            cls.connections.pop(connected_channel_id)
        
        
class Server:
    def __init__(self, current : int, channel_id: int, client : commands.Bot):
        self.current = current
        self.channel_id = channel_id
        self._bot = client
        
    def get_chat(self) -> Chat | None:
        return self._bot.get_cog("Chat")
    
    def connect(self):
        chat = self.get_chat()
        if chat:
            Queue.new_connection(self.current, self.channel_id)
            return True
            
        return False
        
    def stop(self):
        chat = self.get_chat()
        if chat:
            Queue.remove_connection(self.current)
            return True
        
        return False
            
class Talker:
    def __init__(self, channel : discord.TextChannel, client : commands.Bot):
        self.current = channel.id
        self.found_channel : int = 0
        self._bot = client
    
    def add_to_queue(self):
        Queue.add(self.current)

    async def find_server(self) -> Server|None:
        max_repeats = 10
        repeat_amount = 0
        
        while repeat_amount < max_repeats:
            
            if len(Queue.queue) != 0:
                for channel_id in Queue.queue.copy():
                    if channel_id == self.current:
                        continue
                    
                    Queue.remove(channel_id)
                    Queue.remove(self.current)
                    return Server(self.current, channel_id, self._bot)
                
            repeat_amount += 1
            await asyncio.sleep(0.5)
            
        return None
        

async def setup(bot: commands.Bot):
    await bot.add_cog(Chat(bot))