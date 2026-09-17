import discord

from ...dataclasses import Mail
from ...service import KmailService

from ..modal import MailModal

class ReplyButton(discord.ui.Button):
    def __init__(self, service: KmailService, mail: Mail):
        super().__init__(
            style=discord.ButtonStyle.blurple,
            emoji="↩️"
        )
        
        self.service = service
        
        self.mail = mail
        
    async def callback(self, inter: discord.Interaction):
        if self.mail.sender_id == self.mail.recipient_id:
            return await inter.response.send_message("You cannot reply to yourself.", ephemeral=True)
        
        await inter.response.send_modal(MailModal(self.service, self.mail))