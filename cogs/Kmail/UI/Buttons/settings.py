import discord

from ...service import KmailService

class SettingsButton(discord.ui.Button):
    def __init__(self, service: KmailService):
        super().__init__(
            emoji="⚙️",
            style=discord.ButtonStyle.green
        )
        
        self.service = service
        
    async def callback(self, inter: discord.Interaction):
        await inter.response.send_message("aint done yet son", ephemeral=True)