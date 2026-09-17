import discord

from ..service import KmailService
from ..dataclasses import Mail

from .Buttons.disable_pings import DisablePingsButton

from structs.bot import Kero

from structs.messages import Messages

class MailModal(discord.ui.Modal):
    def __init__(self, service: KmailService, mail: Mail | None = None):
        super().__init__(
            title="Reply to mail" if mail else "Post a mail"
        )
        
        self.mail_input = discord.ui.TextInput(
            label="Enter your mail",
            style=discord.TextStyle.paragraph,
            max_length=1024
        )

        self.add_item(self.mail_input)

        self.service = service
        self.mail = mail
        
    async def on_submit(self, inter: discord.Interaction):
        mail_body = self.mail_input.value
        
        sender_id = inter.user.id
        recipient_id = self.mail.sender_id if self.mail else None
        
        mail = await self.service.send(
            sender_id=sender_id,
            body=mail_body,
            recipient_id=recipient_id
        )
        
        if recipient_id and await self.service.has_dms_enabled(recipient_id):
            recipient_user = inter.client.get_user(recipient_id)
            
            if recipient_user is None:
                recipient_user = await inter.client.fetch_user(recipient_id)

            dm = await recipient_user.create_dm()

            view = discord.ui.View()
            view.add_item(
                DisablePingsButton(self.service)
            )

            await dm.send(
                "📫 You've got mail: Someone has replied to your Kmail! "
                "Check your `kmail inbox` to reply to it!\n"
                "-# Don't want to get pinged? Click the button below!",
                view=view,
            )
        
        def truncate(text: str, limit: int):
            if len(text) <= limit:
                return text
            return text[: limit - 3].rstrip() + "..."
        
        description = f"**ID:** `{mail.id}`\n**Body:** {truncate(mail.body, 100)}"
        
        
        await inter.response.send_message(embed=Messages.success(title="Mail has been posted", description=description), ephemeral=True)
        

class RegistrationModal(discord.ui.Modal):
    def __init__(self, service: KmailService):
        super().__init__(
            title="Register a pen name for Kero!",
            timeout=360
        )
        
        self.name_input = discord.ui.TextInput(
            label="Enter a pen name",
            placeholder="This name will be used everywhere in Kmail!",
            max_length=35
        )
        
        self.add_item(self.name_input)
        
        self.service = service
        
    async def on_submit(self, inter: discord.Interaction):
        pen_name = self.name_input.value
        
        user = await self.service.register(
            user_id=inter.user.id,
            name=pen_name
        )
        
        if not user:
            return await inter.response.send_message(embed=Messages.error(description="An error occured while registering the user! Try again later."), ephemeral=True)
        
        description = f"This name will be used everywhere on Kero instead of your display name! You can change this anytime\n**User ID:** {user.id}\n**Pen name:** {user.pen_name}"
        
        await inter.response.send_message(embed=Messages.success(title="User Registered Successfully", description=description), ephemeral=True)