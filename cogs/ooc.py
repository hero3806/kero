from io import BytesIO
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
import aiohttp
import requests

from imports.resourcefinder import Resource

class Ooc(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.command()
    async def ooc(self, ctx:commands.Context):
        try:
            msg = ctx.message
            
            replying_to = msg.reference.resolved
            
            if not replying_to: return
            
            author = replying_to.author
            role_color = author.top_role.color.to_rgb()
            content = replying_to.content
            avatar_url = author.avatar.url if author.avatar else author.default_avatar.url
            
            
            async with aiohttp.ClientSession() as session:
                async with session.get(avatar_url) as resp:
                    avatar_bytes = await resp.read()

            avatar_img = Image.open(BytesIO(avatar_bytes)).convert("RGBA").resize((64, 64))
            mask = Image.new("L", avatar_img.size, 0)
            draw_mask = ImageDraw.Draw(mask)
            draw_mask.ellipse((0, 0, avatar_img.size[0], avatar_img.size[1]), fill=255)
            avatar_img.putalpha(mask)
            font = ImageFont.truetype(Resource.get_font("ggsansREGULAR"), 20)
            username_font = ImageFont.truetype(Resource.get_font("ggsansBOLD"), 22)

            # Calculate image dimensions
            width = 600
            padding = 20
            line_spacing = 6

            # Prepare text
            lines = []
            draw_dummy = ImageDraw.Draw(Image.new("RGB", (1, 1)))
            for line in content.splitlines() or [""]:
                lines.append(line)
            text_height = sum(draw_dummy.textbbox((0, 0), line, font=font)[3] + line_spacing for line in lines)

            height = max(avatar_img.height + padding * 2, text_height + padding * 2 + 20)
            img = Image.new("RGBA", (width, height), (43, 45, 49))  # Discord background
            draw = ImageDraw.Draw(img)

            # Paste avatar
            img.paste(avatar_img, (padding, padding), avatar_img)

            # Draw username and timestamp side by side
            from datetime import datetime
            username_x = padding + 74
            username_y = padding
            username_text = author.display_avatar
            draw.text((username_x, username_y), username_text, font=username_font, fill=role_color)

            # Measure username width to offset timestamp
            username_width = draw.textbbox((0, 0), username_text, font=username_font)[2]
            timestamp = datetime.now().strftime("%-I:%M %p")
            draw.text((username_x + username_width + 10, username_y + 4), timestamp, font=font, fill=(114, 118, 125))

            # Draw message text
            y_text = padding + 28
            for line in lines:
                text_box = draw.textbbox((0, 0), line, font=font)
                draw.text((padding + 74, y_text), line, font=font, fill=(219, 222, 225))
                y_text += text_box[3] + line_spacing

            image_buffer = BytesIO()
            img.save(image_buffer, format="PNG")
            image_buffer.seek(0)
            
            image_data = image_buffer
            ooc_channel = ctx.guild.get_channel(1392853789001650276)
            
            file = discord.File(image_data, filename="ooc_message.png")
            
            message = await ooc_channel.send(content=f"`By: {ctx.author.display_name}`",file=file)
            
            await message.add_reaction(ctx.guild.get_emoji(1328783727182217268)) # upvote emoji W
            await message.add_reaction(ctx.guild.get_emoji(1328783768491921458)) # downvote emoji L
            
        except Exception as e:
            print(e)
        
async def setup(bot):
    await bot.add_cog(Ooc(bot))