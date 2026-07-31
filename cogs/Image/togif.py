import discord
import io

from discord import ButtonStyle
from PIL import Image
        
import imageio.v3 as iio
import numpy as np

from structs.messages import Messages
from .utils.convert import get_image_bytes
from .model import Model

class GIFButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            style= ButtonStyle.blurple, 
            label= "Create GIF", 
        )
    
    async def callback(self, inter: discord.Interaction):
        
        if len(inter.message.attachments) == 0:
            return await inter.response.send_message(
                embed= Messages.error("No valid image found."),
                ephemeral= True
            )
            
        attachment = inter.message.attachments[0]

        bytes = await get_image_bytes(attachment)
        buffer = Model.convert_to_gif(bytes)
        
        await inter.response.send_message(
            content=":white_check_mark: Converted to GIF!",
            file=discord.File(
                fp=buffer,
                filename="kero.gif"
            )
        )
## i am not making this file 67 lines i dont care