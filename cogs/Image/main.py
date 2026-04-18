import discord
from discord import app_commands
from discord.ext import commands

from .model import Model
from .togif import GIFButton
from structs.messages import Messages

class Image(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    
    @commands.command()
    async def caption(self, ctx: commands.Context):
        if len(ctx.message.attachments) == 0:
            return await ctx.send(embed=Messages.error("No valid attachments!"))
                
        attachment = ctx.message.attachments[0]
        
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

async def setup(bot: commands.Bot):
    await bot.add_cog(Image(bot))