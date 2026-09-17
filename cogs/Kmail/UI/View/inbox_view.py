import discord

from ...service import KmailService

from ..Buttons.inbox import InboxButton
from ..Buttons.saved_mails import SavedMailsButton
from ..Buttons.settings import SettingsButton

from .containers import InboxContainer

class InboxView(discord.ui.LayoutView):
    def __init__(self, service: KmailService):
        super().__init__(timeout=1200)
        self.service = service
        
        self.container = InboxContainer()
        
        self.container.mail_action_row.add_item(
            InboxButton(self.service)
        )
        self.container.mail_action_row.add_item(
            SavedMailsButton(self.service)
        )
        
        self.container.settings_action_row.add_item(
            SettingsButton(self.service)
        )
        
        self.add_item(self.container)