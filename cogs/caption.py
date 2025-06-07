import io
import random
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
from imports.resourcefinder import Resource

class Caption(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    def get_caption(self):
        captions = [
            "skibidi",
            "me when",
            "absolute bullshit",
            "mb gng",
            "i shidded",
            "POV: me and ur mom last night",
            "Boris core:",
            "i came",
            "sabrina carpenter",
            "a",
            "Mom: We have a dumbass at home\n\nDumbass at home:",
            "\"can i have a skibidi slicer:\"\n\nHim:",
            "mom said i looked cool",
            "Mom: go play with your cousin\n\n The Cousin:"
        ]
        
        return random.choice(captions)
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True)
    @commands.hybrid_command(name="randomcaption", description="generates a random meme caption for an image")
    async def randomcaption(self, ctx:commands.Context, attachment:discord.Attachment = None):
        if not attachment and ctx.message.attachments:
            attachment = ctx.message.attachments[0]
            
        if not attachment:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Not a vaid attachment!",
                description="No attachment found in the message or in the app command.",
                color=discord.Color.red()
            ), ephemeral=True)
            return
        
        
        img_bytes = await attachment.read()
        
        with Image.open(io.BytesIO(img_bytes)) as img:
            
            try:
                img_width, img_height = img.size

                # Set white box height to occupy top third
                box_height = img_height // 3

                # Resize image to fit bottom 2/3 of original height
                new_img_height = img_height - box_height
                resized_img = img.resize((img_width, new_img_height))

                # Create a new blank image
                final_img = Image.new("RGB", (img_width, img_height), (255, 255, 255))

                # Paste resized image at the bottom
                final_img.paste(resized_img, (0, box_height))

                # Draw on final image
                draw = ImageDraw.Draw(final_img)

                # Draw white rectangle at top
                draw.rectangle([(0, 0), (img_width, box_height)], fill=(255, 255, 255))

                # Get caption and font
                caption = self.get_caption()
                font_path = Resource.get_font(font="Meme")
                font_size = int(box_height * 0.3)
                font = ImageFont.truetype(font_path, font_size)

                # Measure and center text
                text_bbox = draw.textbbox((0, 0), caption, font=font)
                text_width = text_bbox[2] - text_bbox[0]
                text_height = text_bbox[3] - text_bbox[1]
                text_x = (img_width - text_width) / 2
                text_y = (box_height - text_height) / 2

                draw.text((text_x, text_y), caption, font=font, fill=(0, 0, 0))

                # Save final image
                buffer = io.BytesIO()
                final_img.save(buffer, format="PNG")
                buffer.seek(0)
            except Exception as e:
                print("error making image: ", e)

        await ctx.send(file=discord.File(fp=buffer, filename="caption.png"))
        
async def setup(bot: commands.Bot):
    await bot.add_cog(Caption(bot))