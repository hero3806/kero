import discord

from ...dataclasses import Mail

class LikeButton(discord.ui.Button):
    def __init__(self, mail: Mail):
        super().__init__(
            style=discord.ButtonStyle.blurple,
            emoji="❤️"
        )
        
        self.mail = mail
        
    async def callback(self, inter: discord.Interaction):
        pass