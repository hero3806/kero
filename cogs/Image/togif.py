import discord
import io

from discord import ButtonStyle
from PIL import Image
        
import imageio.v3 as iio
import numpy as np

from structs.messages import Messages


class GIFButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            style= ButtonStyle.blurple, 
            label= "Create GIF", 
        )
        
    def _convert_to_gif(self, image):
        # Use controlled quantization to avoid color shifting
        img = Image.open(image).convert("RGB")

        buffer = io.BytesIO()


        # Better palette generation
        img = img.quantize(
            colors=256,
            method=Image.MEDIANCUT,
            dither=Image.FLOYDSTEINBERG
        )
        # Remove any accidental transparency metadata
        if "transparency" in img.info:
            img.info.pop("transparency")

        img.save(
            buffer,
            format="GIF",
            optimize=False,
            transparency=None,
            disposal=2
        )

        buffer.seek(0)
        return buffer
    
    async def callback(self, inter: discord.Interaction):
        
        if len(inter.message.attachments) == 0:
            return await inter.response.send_message(
                embed= Messages.error("No valid image found."),
                ephemeral= True
            )
            
        attachment = inter.message.attachments[0]

        bytes = await attachment.read()
        buffer = self._convert_to_gif(io.BytesIO(bytes))
        
        await inter.response.send_message(
            content=":white_check_mark: Converted to GIF!",
            file=discord.File(
                fp=buffer,
                filename="kero.gif"
            )
        )
## i am not making this file 67 lines i dont care