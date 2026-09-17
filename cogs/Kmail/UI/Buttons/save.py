import discord
from structs.emojis import Emojis

from ...dataclasses import Mail
from ...service import KmailService

from structs.messages import Messages

class SaveButton(discord.ui.Button):
    def __init__(self, service: KmailService, mail: Mail):
        super().__init__(
            style=discord.ButtonStyle.blurple,
            emoji=Emojis.FILE
        )
        
        self.service = service
        self.mail = mail
        
    async def callback(self, inter: discord.Interaction):
        success = await self.service.save_mail(inter.user.id, self.mail.id)
        
        if not success:
            return await inter.response.send_message(embed=Messages.error(title="Saving failed", description="Saving the mail failed, please try again later."), ephemeral=True)
        
        await inter.response.send_message(embed=Messages.success(description="Successfully saved the mail! Check your inbox to find saved mails."), ephemeral=True)