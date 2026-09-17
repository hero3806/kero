import discord

from structs import enum
from structs.messages import Messages

from ..Buttons.save import SaveButton
from ..Buttons.reply import ReplyButton

from ...dataclasses import Mail
from ...service import KmailService

class MailView(discord.ui.LayoutView):
    
    def __init__(self, service: KmailService, mails: list[Mail], title: str = "Kmail feed", disable_buttons: bool = False):
        super().__init__(timeout=1200)

        self.service = service
        self.title = title
        self.disable_buttons = disable_buttons
        self.mails = mails
        self.page = 0

        self.container = discord.ui.Container()
        self.container.accent_color = enum.color

        self.controls = discord.ui.ActionRow()

        self.first_btn = discord.ui.Button(
            label="<<",
            style=discord.ButtonStyle.blurple,
            disabled=True,
        )

        self.prev_btn = discord.ui.Button(
            label="<",
            style=discord.ButtonStyle.blurple,
            disabled=True,
        )

        self.next_btn = discord.ui.Button(
            label=">",
            style=discord.ButtonStyle.blurple,
            disabled=len(mails) <= 1,
        )

        self.last_btn = discord.ui.Button(
            label=">>",
            style=discord.ButtonStyle.blurple,
            disabled=len(mails) <= 1,
        )

        self.first_btn.callback = self.first_cb
        self.prev_btn.callback = self.prev_cb
        self.next_btn.callback = self.next_cb
        self.last_btn.callback = self.last_cb

        self.controls.add_item(self.first_btn)
        self.controls.add_item(self.prev_btn)
        self.controls.add_item(self.next_btn)
        self.controls.add_item(self.last_btn)

        self.add_item(self.container)
        self.add_item(self.controls)
        
        
    async def make_email_embed(self, mail: Mail) -> discord.Embed:
        sender = await self.service.get_user_info(mail.sender_id)

        recipient = (
            await self.service.get_user_info(mail.recipient_id)
            if mail.recipient_id is not None
            else None
        )

        return Messages.embed_factory(
            title=f"*From {sender.pen_name if sender else '???'}*",
            description=(
                f"{mail.body}\n\n"
                f"*To {recipient.pen_name if recipient else '???'}*"
            ),
        )
        
    async def setup(self):
        if not self.mails:
            self.container.add_item(
                discord.ui.TextDisplay(
                    f"### {self.title}\n\nThere are no mails yet."
                )
            )
            self.refresh_buttons()
            return

        await self.render_mail()
        self.refresh_buttons()
        
    async def render_mail(self):
        mail = self.mails[self.page]

        sender = await self.service.get_user_info(mail.sender_id)

        recipient = (
            await self.service.get_user_info(mail.recipient_id)
            if mail.recipient_id is not None
            else None
        )

        self.container.clear_items()

        self.container.add_item(
            discord.ui.TextDisplay(
                (
                    f"### *From {sender.pen_name if sender else '???'}*\n\n{mail.body}\n\n\t\t***To {recipient.pen_name if recipient else '???'}***\n"
                    f"Page {self.page+1}/{len(self.mails)}"
                )
            )
        )

        self.container.add_item(
            discord.ui.Separator()
        )

        # Skip adding the reply and save buttons if true
        if self.disable_buttons: 
            return
        
        actions = discord.ui.ActionRow()

        actions.add_item(
            ReplyButton(self.service, mail)
        )

        actions.add_item(
            SaveButton(self.service, mail)
        )

        self.container.add_item(actions)
        
    async def first_cb(self, inter: discord.Interaction):
        self.page = 0

        await self.render_mail()
        self.refresh_buttons()

        await inter.response.edit_message(view=self)

    async def prev_cb(self, inter: discord.Interaction):
        if self.page > 0:
            self.page -= 1

        await self.render_mail()
        self.refresh_buttons()

        await inter.response.edit_message(view=self)

    async def next_cb(self, inter: discord.Interaction):
        if self.page < len(self.mails) - 1:
            self.page += 1

        await self.render_mail()
        self.refresh_buttons()

        await inter.response.edit_message(view=self)

    async def last_cb(self, inter: discord.Interaction):
        self.page = len(self.mails) - 1

        await self.render_mail()
        self.refresh_buttons()

        await inter.response.edit_message(view=self)

    def refresh_buttons(self):
        last_page = len(self.mails) - 1

        self.first_btn.disabled = self.page == 0
        self.prev_btn.disabled = self.page == 0

        self.next_btn.disabled = self.page >= last_page
        self.last_btn.disabled = self.page >= last_page
   