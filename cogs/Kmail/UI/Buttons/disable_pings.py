import discord

from ...service import KmailService

class DisablePingsButton(discord.ui.Button):
    def __init__(self, service: KmailService):
        super().__init__(
            label="Disable Pings",
            style=discord.ButtonStyle.red
        )
        
        self.service = service
        
    async def callback(self, inter: discord.Interaction):
        await self.service.update_user_info(
            user_id=inter.user.id,
            dm_user=False
        )
        
        await inter.response.send_message("You will no longer be updated when someone replies to your Kmail, to re-enable this feature, open your settings from your inbox and re-enable this feature.")