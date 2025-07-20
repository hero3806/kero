from io import BytesIO
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont, ImageOps
import aiohttp
import textwrap
from discord import Color

from imports.resourcefinder import Resource

class Ooc(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
    
    def get_visible_role_color(sel, member: discord.Member) -> Color | None:
        for role in sorted(member.roles, reverse=True):  # highest to lowest
            
            color = role.color  # fallback solid color

            try:
                if color.to_rgb() != (0, 0, 0):
                    return color.to_rgb()
            except Exception:
                # Some older roles or edge cases might not return to_rgb()
                continue

        return None
    
    async def get_message_image(self, messages):
        try:
            first_message = messages[0]
            author : discord.Member = first_message.author
            role_color = self.get_visible_role_color(author)
            avatar_url = author.avatar.url if author.avatar else author.default_avatar.url

            # Download avatar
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

            # Build full message text from multiple messages
            full_text = "\n".join(msg.content for msg in messages if msg.content)

            width = 600
            padding = 20
            line_spacing = 6

            lines = full_text.splitlines() or [""]
            wrapped_lines = []
            for line in lines:
                wrapped = textwrap.wrap(line, width=50, break_long_words=True, break_on_hyphens=False)  # Same width as above
                wrapped_lines.extend(wrapped if wrapped else [""])
            text_height = sum(font.getbbox(line)[3] + line_spacing for line in wrapped_lines)

            chip_height = 26
            reaction_needed = first_message.reactions and len(first_message.reactions) > 0
            estimated_reaction_height = chip_height + 10 if reaction_needed else 0

            height = max(avatar_img.height + padding * 2, text_height + padding * 2 + 20 + estimated_reaction_height)
            img = Image.new("RGBA", (width, height), (43, 45, 49))
            draw = ImageDraw.Draw(img)

            img.paste(avatar_img, (padding, padding), avatar_img)

            from datetime import datetime
            username_x = padding + 74
            username_y = padding

            # Handle reply preview if exists
            reply = None
            if first_message.reference:
                try:
                    reply = await first_message.channel.fetch_message(first_message.reference.message_id)
                except:
                    pass
            reply_offset = 0
            if reply:
                reply_author_name = reply.author.display_name
                reply_preview = reply.content.strip().replace("\n", " ")
                if len(reply_preview) > 50:
                    reply_preview = reply_preview[:47] + "..."
                
                reply_font = ImageFont.truetype(Resource.get_font("ggsansREGULAR"), 18)
                gray_color = (148, 155, 164)
                light_gray_color = (200, 200, 200)

                draw.text((username_x, username_y), f"{reply_author_name}", font=reply_font, fill=gray_color)
                draw.text((username_x + 5 + draw.textbbox((0, 0), reply_author_name, font=reply_font)[2], username_y), f"{reply_preview}", font=reply_font, fill=light_gray_color)

                reply_offset = 20  # push main username down a bit

            # Shift username and message drawing below reply preview
            draw.text((username_x, username_y + reply_offset), author.display_name, font=username_font, fill=role_color)

            username_width = draw.textbbox((0, 0), author.display_name, font=username_font)[2]
            timestamp = datetime.now().strftime("%-I:%M %p")
            draw.text((username_x + username_width + 10, username_y + 4 + reply_offset), timestamp, font=font, fill=(114, 118, 125))

            y_text = padding + 28 + reply_offset
            for line in wrapped_lines:
                bbox = draw.textbbox((padding + 74, y_text), line, font=font)
                draw.text((padding + 74, y_text), line, font=font, fill=(219, 222, 225))
                y_text += bbox[3] - bbox[1] + line_spacing

            reactions = first_message.reactions
            if reactions:
                reaction_y = y_text + 10
                chip_padding = 6
                chip_margin = 4
                x_cursor = padding + 74

                for reaction in reactions:
                    emoji = reaction.emoji
                    count = reaction.count

                    # Try to get image of emoji if it's custom
                    if hasattr(emoji, "url"):
                        async with aiohttp.ClientSession() as session:
                            async with session.get(emoji.url) as resp:
                                emoji_bytes = await resp.read()
                        emoji_img = Image.open(BytesIO(emoji_bytes)).convert("RGBA").resize((20, 20))
                    else:
                        # fallback: draw unicode emoji as text
                        unicode_hex = '-'.join(f"{ord(c):x}" for c in emoji)
                        url = f"https://cdnjs.cloudflare.com/ajax/libs/twemoji/14.0.2/72x72/{unicode_hex}.png"
                        async with aiohttp.ClientSession() as session:
                            async with session.get(url) as resp:
                                emoji_bytes = await resp.read()
                        emoji_img = Image.open(BytesIO(emoji_bytes)).convert("RGBA").resize((20, 20))

                    count_text = str(count)
                    count_bbox = draw.textbbox((0, 0), count_text, font=font)
                    count_width = count_bbox[2] - count_bbox[0]

                    chip_width = chip_padding + emoji_img.width + 6 + count_width + chip_padding
                    chip_height = 26

                    # Create chip with transparent background
                    chip_box = Image.new("RGBA", (chip_width, chip_height), (0, 0, 0, 0))
                    chip_draw = ImageDraw.Draw(chip_box)

                    # Draw clean pill outline by layering
                    bg_color = (54, 57, 94)  # corrected Discord-like chip background
                    outline_color = (88, 101, 242)  # active border outline
                    radius = 8

                    # Draw outer border (simulate outline)
                    chip_draw.rounded_rectangle(
                        [(0, 0), (chip_width - 1, chip_height - 1)],
                        radius=radius,
                        fill=outline_color
                    )

                    # Draw inner background on top to simulate clean border
                    chip_draw.rounded_rectangle(
                        [(1, 1), (chip_width - 2, chip_height - 2)],
                        radius=radius - 1,
                        fill=bg_color
                    )
                    
                    # Paste emoji
                    chip_box.paste(emoji_img, (chip_padding, (chip_height - emoji_img.height) // 2), emoji_img)

                    # Draw count
                    text_x = chip_padding + emoji_img.width + 6
                    text_y = (chip_height - (count_bbox[3] - count_bbox[1])) // 2 - count_bbox[1]
                    chip_draw.text(
                        (text_x, text_y),
                        count_text,
                        font=font,
                        fill=(255, 255, 255)
                    )

                    img.paste(chip_box, (x_cursor, reaction_y), chip_box)
                    x_cursor += chip_width + chip_margin

            image_buffer = BytesIO()
            img.save(image_buffer, format="PNG")
            image_buffer.seek(0)
            return image_buffer
        except Exception as e:
            print(e)
    
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction:discord.Reaction, user:discord.User):
        if user.bot: return
        
        try:
            message = reaction.message
            
            if user.id == message.author.id:
                
                image_data = await self.get_message_image([message])
                file = discord.File(image_data, filename="ooc_message.png")
                
                guild = message.guild
                shame_channel = guild.get_channel(1385380715952083125)
                
                msg = await shame_channel.send(content="bro self reacted 🥀💔", file=file)
                
                await msg.add_reaction("🥀")
                await msg.add_reaction("💔")
        except Exception as e:
            print(e)
        
        
    @commands.command()
    async def ooc(self, ctx:commands.Context, msgs: str = None):
        try:
            msg = ctx.message
            channel = ctx.channel
            base_message = msg.reference.resolved if msg.reference else None
            
            if not base_message: return
            
            if msgs:
                amount = int(msgs[:-1])
                direction = msgs[-1].lower()
                
                if direction == "a":
                    messages = []
                    async for m in channel.history(after=base_message.created_at, limit=amount):
                        if m.author == base_message.author:
                            messages.append(m)
                    messages.insert(0, base_message)  # include replied message first

                elif direction == "b":
                    messages = []
                    async for m in channel.history(before=base_message.created_at, limit=amount):
                        if m.author == base_message.author:
                            messages.append(m)
                    messages.reverse()
                    messages.append(base_message)

            else:
                messages = [base_message]
                            
            
            
            image_data = await self.get_message_image(messages)
            
            ooc_channel = ctx.guild.get_channel(1392853789001650276)
            
            file = discord.File(image_data, filename="ooc_message.png")
            
            message = await ooc_channel.send(content=f"`By: {ctx.author.display_name}`",file=file)
            
            await message.add_reaction(ctx.guild.get_emoji(1328783727182217268)) # upvote emoji W
            await message.add_reaction(ctx.guild.get_emoji(1328783768491921458)) # downvote emoji L
            
        except Exception as e:
            print(e)
        
async def setup(bot):
    await bot.add_cog(Ooc(bot))