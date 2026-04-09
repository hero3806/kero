from discord.ext import commands

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .main import Chat
from .queue import Queue

class Server:
    def __init__(self, current : int, channel_id: int, client : commands.Bot):
        self.current = current
        self.channel_id = channel_id
        self._bot = client
        
    def get_chat(self) -> "Chat | None":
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