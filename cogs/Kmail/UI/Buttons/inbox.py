import discord

from ...service import KmailService
from ..View.mail_view import MailView

class InboxButton(discord.ui.Button):
    def __init__(self, service: KmailService):
        super().__init__(
            emoji="📫",
            style=discord.ButtonStyle.green
        )
        
        self.service = service
        
    async def callback(self, inter: discord.Interaction):
        mails = await self.service.get_user_mails(inter.user.id)
        
        view = MailView(self.service, mails, title="Mail inbox")
        await view.setup()
        
        await inter.response.send_message(view=view, ephemeral=True)
        
        