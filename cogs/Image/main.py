import discord
from discord import app_commands
from discord.ext import commands

from .utils.convert import get_image_bytes
from structs import attachments

from .model import Model
from .togif import GIFButton
from structs.messages import Messages

class Image(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    
    @attachments.require_attachment()
    @commands.command()
    async def caption(self, ctx: commands.Context, attachment: discord.Attachment):
        model = Model(attachment)
        buffer = await model.generate_caption_image()
        
        view = discord.ui.View()
        view.add_item(GIFButton())
        
        await ctx.send(
            file=discord.File(
                fp=buffer,
                filename="kero_caption.png"
            ),
            view=view
        )
    
    @attachments.require_attachment()
    @commands.command()
    async def togif(self, ctx:commands.Context, attachment: discord.Attachment):
        bytes = await get_image_bytes(attachment)
        gif = Model.convert_to_gif(bytes)
        
        await ctx.send(
            content="Converted to GIF!",
            file=discord.File(
                fp=gif,
                filename="kero.gif"
            )
        )
        
    
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="caption",
        description="Generates a caption image."
    )
    async def app_caption(self, inter: discord.Interaction, attachment: discord.Attachment, caption:str = None):
        await inter.response.defer(thinking=True)
        
        model = Model(attachment)
        buffer = await model.generate_caption_image(caption)
        
        view = discord.ui.View()
        view.add_item(GIFButton())
        
        await inter.followup.send(
            file=discord.File(
                fp=buffer,
                filename="kero_caption.png"
            ),
            view=view
        )
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="imagetogif",
        description="Generates a GIF."
    )
    async def app_togif(self, inter:discord.Interaction, attachment: discord.Attachment):
        bytes = await get_image_bytes(attachment)
        gif = Model.convert_to_gif(bytes)
        
        await inter.response.send_message(
            content="",
            file=discord.File(
                fp=gif,
                filename="kero.gif"
            )
        )
    

async def setup(bot: commands.Bot):
    await bot.add_cog(Image(bot))