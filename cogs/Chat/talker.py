import discord
import asyncio
from discord.ext import commands

from .queue import Queue
from .server import Server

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