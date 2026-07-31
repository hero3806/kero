import discord

from .emojis import Emojis

class Messages:
    
    # Helper function that creates a success embed that is customizable.
    def success(description:str, title: str = None):
        return discord.Embed(
            title=f"{Emojis.TICK}Success: {title}",
            description=description,
            color=discord.Color.green()
        )
        
    # Helper function taht creates an error embed that is customizable.
    def error(description:str, title: str = None):
        return discord.Embed(
            title=f"{Emojis.X1} An error occured: {title}",
            description=description,
            color=discord.Color.red()
        )