import discord

class LinkButton(discord.ui.Button):
    def __init__(self, url):
        super().__init__(
            label="Post", 
            style=discord.ButtonStyle.link, 
            url=url
        )