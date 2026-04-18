import discord

from structs import enum

class Container(discord.ui.Container):

    author = discord.ui.Section(
        discord.ui.TextDisplay(""),
        accessory=discord.ui.Thumbnail("")
    )
    
    sep0 = discord.ui.Separator(visible=True)
    title = discord.ui.Section(
        discord.ui.TextDisplay("sup"),
        accessory=discord.ui.TextDisplay("")
    )
    sep1 = discord.ui.Separator(visible=True)
    
    description = discord.ui.TextDisplay("")
    
    sep2 = discord.ui.Separator(visible=False)
    
    images = discord.ui.MediaGallery()
    upvotes = discord.ui.TextDisplay("")
    
    sep3 = discord.ui.Separator(visible=True)
    
    footer = discord.ui.TextDisplay("")
    
    def __init__(self):
        super().__init__(accent_color=enum.reddit_color)