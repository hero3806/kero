import datetime

import discord

from structs import enum

from .emojis import Emojis

class Messages:
    
    # Helper function that creates a success embed that is customizable.
    @staticmethod
    def success(description:str, title: str = None):
        return discord.Embed(
            title=f"{Emojis.TICK}Success: {title}",
            description=description,
            color=discord.Color.green()
        )
        
    # Helper function taht creates an error embed that is customizable.
    @staticmethod
    def error(description:str, title: str = None):
        return discord.Embed(
            title=f"{Emojis.X1} An error occured: {title}",
            description=description,
            color=discord.Color.red()
        )
        
    @staticmethod
    def embed_factory(title: str, description: str = None, img_url: str = None):
        embed = discord.Embed(
            title=title,
            description=description,
            color=enum.color
        )
        if img_url:
            embed.set_image(url=img_url)
            
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        return embed