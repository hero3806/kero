import discord

from ...service import KmailService

from ..View.mail_view import MailView

from structs.emojis import Emojis

class SavedMailsButton(discord.ui.Button):
    def __init__(self, service: KmailService):
        super().__init__(
            emoji=Emojis.FILE,
            style=discord.ButtonStyle.green
        )
        
        self.service = service
        
    async def callback(self, inter: discord.Interaction):
        mails = await self.service.get_saved_mails(inter.user.id)
        
        view = MailView(self.service, mails, title="Saved mails")
        await view.setup()
        
        await inter.response.send_message(view=view, ephemeral=True)