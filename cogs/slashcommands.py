import datetime
from io import BytesIO
import io
import random
import aiohttp
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
import requests
from cogs.apis import PaginationView
from imports.resourcefinder import Resource

class SlashCommands(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.session = aiohttp.ClientSession()
        self.webhook_cache = {}
        self.country_language_map = {
            "united states": ("US", "en"),
            "usa": ("US", "en"),
            "india": ("IN", "en"),
            "united kingdom": ("GB", "en"),
            "uk": ("GB", "en"),
            "canada": ("CA", "en"),
            "australia": ("AU", "en"),
            "south korea": ("KR", "ko"),
            "korea": ("KR", "ko"),
            "japan": ("JP", "ja"),
            "france": ("FR", "fr"),
            "italy": ("IT", "it"),
            "spain": ("ES", "es"),
            "mexico": ("MX", "es"),
            "brazil": ("BR", "pt"),
            "china": ("CN", "zh-CN"),
            "taiwan": ("TW", "zh-TW"),
            "russia": ("RU", "ru"),
            "netherlands": ("NL", "nl"),
            "sweden": ("SE", "sv"),
            "norway": ("NO", "no"),
            "denmark": ("DK", "da"),
            "turkey": ("TR", "tr"),
            "indonesia": ("ID", "id"),
            "israel": ("IL", "he"),
            "ukraine": ("UA", "uk"),
            "south africa": ("ZA", "en"),
            "argentina": ("AR", "es"),
            "singapore": ("SG", "en"),
            "pakistan": ("PK", "en"),
            "philippines": ("PH", "en"),
            "poland": ("PL", "pl"),
            "bulgaria": ("BG", "bg"),
        }
        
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

    async def get_avatar_bytes(self, avatar_url: str) -> bytes:
        """Helper function to fetch the avatar as bytes."""
        async with self.session.get(avatar_url) as response:
            if response.status == 200:
                avatar_bytes = await response.read()
                return avatar_bytes
            else:
                raise Exception(f"Failed to fetch avatar, status code: {response.status}")
            
    def get_meme(self, subreddit:str, is_owner: bool):
        url = f"https://meme-api.com/gimme/{subreddit}"
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code != 200:
                return "Meme Not Found", None, f"Error fetching meme: HTTP {response.status_code}"

            try:
                data = response.json()
            except ValueError:
                return "Meme Not Found", None, "Error fetching meme: Invalid JSON returned"

            # Check for API-specific error messages
            if "message" in data:
                return "Meme Not Found", None, "Error fetching meme: " + data["message"]

            if data.get("nsfw", False) and not is_owner:
                return "🔞 NSFW Content Blocked", None, "The content is marked as NSFW and has been blocked."
            
            # Continue as normal
            title = data.get("title", "Unknown Meme")
            image_url = data.get("url")
            description = data.get("selftext", "")

            return title, image_url, description

        except Exception as e:
            print(f"Error fetching meme: {e}")
            return "Meme Not Found", None, "Error fetching meme"
            
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="reddit",
        description="shows a random reddit meme"
    )
    async def reddit(self, inter:discord.Interaction, subreddit:str):
        await inter.response.defer(thinking=True)
        
        try:
            if "r/" in subreddit:
                subreddit = subreddit[2:]
                
            def is_owner():
                return isinstance(inter.channel, discord.DMChannel)
            
            cog = self.client.get_cog("APIs")
            posts = cog.get_meme(subreddit=subreddit, is_owner=is_owner())

            view = PaginationView(posts=posts)
            
            first = posts[0]
            embed = view.render_embed(first['title'], first['url'], first['subreddit'])
            
            await inter.followup.send(embed=embed, view=view)
            
        except Exception as e:
            print(e)
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="ship",
        description="ships 2 people iykyk"
    )
    async def shipping(self,inter: discord.Interaction,user1:discord.User,user2:discord.User):
        """ship someone wt someone"""
        try:
            base = Resource.get_image("ship")
            
            with Image.open(base) as img:
                
                draw = ImageDraw.Draw(img)
                color = (0,0,0)
                font_path = Resource.get_font("ARIAL")
                font = ImageFont.truetype(font_path, size=50)
                
                username1 = user1.display_name
                username2 = user2.display_name
                
                img_width, img_height = img.size
                
                def truncate_text(text, font, max_width):
                    while font.getbbox(text)[2] > max_width:
                        text = text[:-1]
                    if len(text) < len(username1) or len(text) < len(username2):
                        text += "..."
                    return text
                
                def draw_text_with_outline(draw, position, text, font, fill, outline_color, outline_width=3):
                    """Draw text with an outline."""
                    x, y = position
                    # Draw outline (multiple offsets around the text)
                    for dx in range(-outline_width, outline_width + 1):
                        for dy in range(-outline_width, outline_width + 1):
                            if dx != 0 or dy != 0:  # Avoid drawing the main text twice
                                draw.text((x + dx, y + dy), text, font=font, fill=outline_color)
                    
                    draw.text((x, y), text, font=font, fill=fill)
                
                max_text_width = int(img_width * 0.4)
                
                username1 = truncate_text(user1.name, font, max_text_width)
                username2 = truncate_text(user2.name, font, max_text_width)
                
                img_width, img_height = img.size
                
                text1_bbox = font.getbbox(username1)
                text2_bbox = font.getbbox(username2)
                
                text1_width = text1_bbox[2] - text1_bbox[0]  # Width of username1
                text1_height = text1_bbox[3] - text1_bbox[1]  # Height of username1
                text2_width = text2_bbox[2] - text2_bbox[0]  # Width of username2
                text2_height = text2_bbox[3] - text2_bbox[1]
                
                position1 = (
                    int((img_width * 0.25) - (text1_width / 2)), 
                    int((img_height / 2) - (text1_height / 2)+115)
                )
                
                position2 = (
                    int((img_width * 0.75) - (text2_width / 2)), 
                    int((img_height / 2) - (text2_height / 2)+115)
                )
                
                avatar_url1 = user1.avatar.url
                avatar_url2 = user2.avatar.url
                avatar_bytes1 = await self.get_avatar_bytes(avatar_url1)
                avatar_bytes2 = await self.get_avatar_bytes(avatar_url2)
                
                overlay_image1 = Image.open(BytesIO(avatar_bytes1))
                overlay_image2 = Image.open(BytesIO(avatar_bytes2))
                
                avatar_size = (330, 330)
                overlay_image1 = overlay_image1.resize(avatar_size)
                overlay_image2 = overlay_image2.resize(avatar_size)
                
                overlay_position1 = (int((img_width * 0.25)-(avatar_size[0]/2)),int(((img_height/2) - (avatar_size[1]/2))-70))
                overlay_position2 = (int((img_width * 0.75)-(avatar_size[0]/2)),int(((img_height/2) - (avatar_size[1]/2))-70))
                
                img.paste(overlay_image1, overlay_position1, overlay_image1 if overlay_image1.mode == 'RGBA' else None)
                img.paste(overlay_image2, overlay_position2, overlay_image2 if overlay_image2.mode == 'RGBA' else None)
                
                percentage = random.randint(0,1000)
                
                color_new = (255,255,255)
                outline_color = (0, 0, 0)
                
                textperc = f"{percentage}%"
                
                pixelfont_path = Resource.get_font("Minecraft")
                pixelfont = ImageFont.truetype(pixelfont_path, size=50)
                
                textperc_bbox = pixelfont.getbbox(textperc)
                textperc_width = textperc_bbox[2] - textperc_bbox[0]
                textperc_height = textperc_bbox[3] - textperc_bbox[1]
                
                perc_position = (
                    int((img_width/2) - (textperc_width/2)),
                    int((img_height/2)+260-(textperc_height/2))
                )

                draw.text(position1, username1, fill=color, font=font)
                draw.text(position2, username2, fill=color, font=font)
                
                draw_text_with_outline(draw, perc_position, textperc, fill=color_new, font=pixelfont, outline_color=outline_color)
                
                buffer = BytesIO()
                img.save(buffer, format="PNG")
                buffer.seek(0)
                
            await inter.response.send_message(file=discord.File(fp=buffer, filename="ship.png"))
        except Exception as e:
            print(f"ERROR FOUND!: {e}")
            
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="randomcaption",
        description="generates a random meme caption for an image"
    )
    async def randomcaption(self, inter:discord.Interaction, attachment: discord.Attachment, caption_txt:str = None):
        await inter.response.defer()
        img_bytes = await attachment.read()
        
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
                
        await inter.followup.send(file=discord.File(fp=buffer, filename="caption.png"))
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="togif",
        description="converts an image to gif"
    )
    async def togif(self, inter:discord.Interaction, attachment:discord.Attachment):
        img_bytes = await attachment.read()
        
        buffer = self.convert_to_gif(io.BytesIO(img_bytes))
        
        await inter.response.send_message(file=discord.File(fp=buffer, filename="kero.gif"))
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="news",
        description="generates a random meme caption for an image"
    )
    async def news(self, inter:discord.Interaction, country: str = "south korea", query: str = ""):
        try:
            obj = self.client.get_cog("Fun")
            print("country="+ country)
            print("query="+ query)
            
            await inter.response.send_message("📰 Getting the latest news...")
            
            if country not in self.country_language_map.keys():
                countries = f"`{", ".join(country for country in self.country_language_map.keys())}`"
                
                await inter.followup.send(content=f"This is not a valid country!\nHere is an entire country list available.\n\n{countries}", ephemeral=True)
                return
            
            print("Getting news feed...")
            
            if query == "":
                news_feed = obj.get_news_rss(region=country)
            else:
                news_feed = obj.get_news_rss(query, country)
                
            print("News feed aquired!")
            
            embed = discord.Embed(
                title=news_feed["title"],
                url=news_feed["link"],
                description=f"Published on: `{news_feed["published"]}`"
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            embed.set_footer(text="Powered by Google News", icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/Google_News_icon.svg/1200px-Google_News_icon.svg.png")
            image_path = news_feed.get("image")
            
            if image_path:
                embed.set_image(url=image_path)
                await inter.followup.send(embed=embed)
            else:
                fallback_path = Resource.get_image("keronews")
                file = discord.File(fallback_path, filename="keronews.png")
                embed.set_image(url="attachment://keronews.png")
                
                await inter.followup.send(embed=embed, file=file)
                
        except Exception as e:
            print(e)
        
async def setup(bot:commands.Bot):
    await bot.add_cog(SlashCommands(bot))