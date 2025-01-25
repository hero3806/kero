import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
from custom_extensions.resourcefinder import Resource

class SlashCommands(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="simp",
        description="ships 2 people iykyk"
    )
    async def shipping(self,interaction: discord.Interaction,user1:discord.User,user2:discord.User):
        """ship someone wt someone"""
        base = Resource.get_image("")