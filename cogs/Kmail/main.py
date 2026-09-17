import discord
from discord import app_commands
from discord.ext import commands

from structs.bot import Kero

from .service import KmailService

from .UI.modal import MailModal
from .UI.modal import RegistrationModal
from .UI.View.mail_view import MailView
from .UI.View.inbox_view import InboxView

class Kmail(commands.Cog):
    def __init__(self, client: Kero):
        self.client = client
        self.service = KmailService(self.client)

    kmail_appcommand = app_commands.Group(
        name="kmail",
        description="Read, post or reply to anonymous mails!",
        allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
        allowed_installs=app_commands.AppInstallationType(user=True)
    )
    
    async def register_user(self, inter: discord.Interaction, message: str):
        await inter.response.send_modal(RegistrationModal(self.service))
        await inter.followup.send(message, ephemeral=True)
    
    @kmail_appcommand.command(
        name="post",
        description="Post an anonymous letter to the whole world!"
    )
    async def post(self, inter: discord.Interaction):
        if not await self.service.is_user_registered(inter.user.id):
            return await self.register_user(inter, message="You have not registed on Kmail! Please register a pen name.")
            
        await inter.response.send_modal(MailModal(self.service))
        
    @kmail_appcommand.command(
        name="feed",
        description="Check out letters from strangers and reply to them!"
    )
    async def feed(self, inter: discord.Interaction):
        if not await self.service.is_user_registered(inter.user.id):
            return await self.register_user(inter, message="You have not registed on Kmail! Please register a pen name.")
        
        feed = await self.service.get_feed(10)
        
        view = MailView(service=self.service, mails=feed)
        
        await view.setup()
        
        await inter.response.send_message(view=view)
    
    @kmail_appcommand.command(
        name="inbox",
        description="Check out your mailbox for replies and saved mails/letters."
    )
    async def inbox(self, inter: discord.Interaction):
        if not await self.service.is_user_registered(inter.user.id):
            return await self.register_user(inter, message="You have not registed on Kmail! Please register a pen name.")
        
        view = InboxView(self.service)
        
        await inter.response.send_message(view=view, ephemeral=True)
    
    @kmail_appcommand.command(
        name="register",
        description="Register a pen name that will be used for letters/mails!"
    )
    async def register(self, inter: discord.Interaction):
        await self.register_user(inter, message="Register a pen name! This will be used everywhere in Kmail.")

async def setup(bot: Kero):
    await bot.add_cog(Kmail(bot))