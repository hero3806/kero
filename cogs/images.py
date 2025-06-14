import io
import random
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
from imports.resourcefinder import Resource

class Images(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    def convert_to_gif(self, image):
        img = Image.open(image)
        buffer = io.BytesIO()
        img.save(buffer, format="GIF")
        buffer.seek(0)
        return buffer
    
    def get_caption(self):
        captions = [
            "me when",
            "absolute bullshit",
            "mb gng",
            "i shidded",
            "POV: me and ur mom last night",
            "Boris core:",
            "i came",
            "sabrina carpenter without makeup",
            "mom said i looked cool",
            "Mom: go play with your cousin\n\n The Cousin:",
            "#relatable",
            "Top 10 dumbasses",
            "mom said im handsome",
            "Discord mod core:",
            "brainrot is healthier than ts",
            "POV: i did ur mom",
            "POV: ur getting raped by boris",
            "boris is thumbs",
            "this is the reason RB got deleted",
            "rent CANNOT be this high",
            "this is so unc status",
            "its giving manchild",
            "ant woke up from the grave just to delete ts",
            "most normal person in RB",
            "porn is healthier than this",
            "this feels like a slur",
            "this is the reason camille isn't with boris",
            "virginity syndrome",
            "Sabrina Carpenter in bed:",
            "boris's only competition",
            "have you ever tried this one?",
            "certified pedophile",
            "this made me gay",
            "bro is NOT him",
            "me after gunning down an entire village",
            "me last night after i absolutely railed ur mom",
            "i am the danger",
            "this makes me want to kms",
            "this guy got more game than boris",
            "he found out who was in paris",
            "bottie pottied looking at this"
        ]
        
        return random.choice(captions)
        
    @commands.command()
    async def randomcaption(self, ctx:commands.Context, caption_txt:str = None):
        
        attachment = None
        
        if ctx.message.attachments:
            attachment = ctx.message.attachments[0]
            
        if not attachment:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Not a vaid attachment!",
                description="No attachment found in the message or in the app command.",
                color=discord.Color.red()
            ), ephemeral=True)
            return
        
        img_bytes = await attachment.read()
        ctx.guild.get_role()
        with Image.open(io.BytesIO(img_bytes)) as img:
            
            try:
                img_width, img_height = img.size
                
                # Enlarge small images if needed
                min_width = 500
                min_height = 500
                scale_factor = max(min_width / img_width, min_height / img_height, 1)
                if scale_factor > 1:
                    new_width = int(img_width * scale_factor)
                    new_height = int(img_height * scale_factor)
                    img = img.resize((new_width, new_height), resample=Image.LANCZOS)
                    img_width, img_height = img.size  # update dimensions
                    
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
                if caption_txt:
                    caption = caption_txt
                else:
                    caption = self.get_caption()
                    
                font_path = Resource.get_font(font="Meme")
                font_size = int(box_height * 0.3)
                
                font = ImageFont.truetype(font_path, font_size)

                # Wrap text if necessary
                def wrap_text(text, font, max_width):
                    words = text.split()
                    lines = []
                    current_line = ""

                    for word in words:
                        test_line = f"{current_line} {word}".strip()
                        test_bbox = draw.textbbox((0, 0), test_line, font=font)
                        test_width = test_bbox[2] - test_bbox[0]
                        if test_width <= max_width:
                            current_line = test_line
                        else:
                            lines.append(current_line)
                            current_line = word
                    if current_line:
                        lines.append(current_line)
                    return lines

                # Generate wrapped lines
                wrapped_lines = wrap_text(caption, font, img_width * 0.95)
                line_spacing = 10  # spacing between lines
                total_text_height = sum([draw.textbbox((0, 0), line, font=font)[3] - draw.textbbox((0, 0), line, font=font)[1] for line in wrapped_lines]) + (len(wrapped_lines) - 1) * line_spacing

                # Draw each line centered
                current_y = (box_height - total_text_height) / 2
                for line in wrapped_lines:
                    text_bbox = draw.textbbox((0, 0), line, font=font)
                    text_width = text_bbox[2] - text_bbox[0]
                    text_height = text_bbox[3] - text_bbox[1]
                    text_x = (img_width - text_width) / 2
                    draw.text((text_x, current_y), line, font=font, fill=(0, 0, 0))
                    current_y += text_height + line_spacing

                # Save final image
                buffer = io.BytesIO()
                final_img.save(buffer, format="PNG")
                buffer.seek(0)
            except Exception as e:
                print("error making image: ", e)

        await ctx.send(file=discord.File(fp=buffer, filename="caption.png"))
        
    @commands.command()
    async def togif(self, ctx:commands.Context):
        attachment = None
        
        if ctx.message.attachments:
            attachment = ctx.message.attachments[0]
        
        if not attachment:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Not a vaid attachment!",
                description="No attachment found in the message.",
                color=discord.Color.red()
            ), ephemeral=True)
            return
        
        img_bytes = await attachment.read()
        
        buffer = self.convert_to_gif(io.BytesIO(img_bytes))
        
        await ctx.send(file=discord.File(fp=buffer, filename="kero.gif"))

        
        
async def setup(bot: commands.Bot):
    await bot.add_cog(Images(bot))