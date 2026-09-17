import discord

from discord.ui import TextDisplay
from discord.ui import ActionRow
from discord.ui import Separator

from structs.emojis import Emojis
from structs import enum

class InboxContainer(discord.ui.Container):
    def __init__(self):
        super().__init__(accent_color=enum.color)
    
    title = TextDisplay(f"### {Emojis.CLOCK} Welcome to your Inbox!")
    
    seperator1 = Separator()
    
    mails_desc = TextDisplay(f"Click the **[📫]** button below to check all your recently replied emails or click the **[{Emojis.FILE}]** button to check the emails you've recieved!")
    
    mail_action_row = ActionRow()
    
    seperator2 = Separator()
    
    settings_dec = TextDisplay("Click the **[⚙️]** button to open your settings!")
    
    settings_action_row = ActionRow()

