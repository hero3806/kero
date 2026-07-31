import io

from discord import Attachment


async def get_image_bytes(attachment: Attachment):
    return io.BytesIO(await attachment.read())