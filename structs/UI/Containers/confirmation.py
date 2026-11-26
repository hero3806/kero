from typing import Callable

import discord

from structs import enum
from structs.emojis import Emojis

type CallbackFunction = Callable[[discord.ui.Button, discord.Interaction], None]

class Confirmation(discord.ui.Container):
    """
    ## Kero UI
    Provides a container for basic accept and deny values.
    """
    
    title = discord.ui.TextDisplay("## Placeholder Title")
    description = discord.ui.TextDisplay("hi")
    
    image = discord.ui.MediaGallery()
    
    sep = discord.ui.Separator()
    
    action_row = discord.ui.ActionRow()
    
    def __init__(self, title: str, accept_fn: CallbackFunction, deny_fn: CallbackFunction, desc: str | None = None, image_url: str | None = None):
        super().__init__(accent_color=enum.color)
        self.title.content= f"## {title}"
        
        if not desc:
            self.remove_item(self.description)
        else:
            self.description.content = desc
            
        if not image_url:
            self.remove_item(self.image)
        else:
            self.image.add_item(media=image_url)
        
        self.accept = Accept(self, accept_fn)
        self.deny = Deny(self, deny_fn)
        
        self.action_row.add_item(self.accept)
        self.action_row.add_item(self.deny)
        
        
class Accept(discord.ui.Button):
    def __init__(self, container: Confirmation, callback_fn: CallbackFunction):
        super().__init__(
            style=discord.ButtonStyle.green,
            emoji=Emojis.TICK
        )
        
        self.container = container
        self.callback_fn = callback_fn
        
        
    async def callback(self, inter:discord.Interaction):
        await self.callback_fn(self, inter)
            
class Deny(discord.ui.Button):
    def __init__(self, container: Confirmation, callback_fn: CallbackFunction):
        super().__init__(
            style=discord.ButtonStyle.red,
            emoji=Emojis.X1
        )
        
        self.container = container
        self.callback_fn = callback_fn
        
    async def callback(self, inter:discord.Interaction):
        await self.callback_fn(self, inter)