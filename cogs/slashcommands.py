from io import BytesIO
import random
import aiohttp
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont
import requests
from imports.resourcefinder import Resource

class SlashCommands(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.session = aiohttp.ClientSession()
        self.webhook_cache = {}
        
    async def get_avatar_bytes(self, avatar_url: str) -> bytes:
        """Helper function to fetch the avatar as bytes."""
        async with self.session.get(avatar_url) as response:
            if response.status == 200:
                avatar_bytes = await response.read()
                return avatar_bytes
            else:
                raise Exception(f"Failed to fetch avatar, status code: {response.status}")
            
    def get_meme(self, subreddit:str):
        url = f"https://meme-api.com/gimme/{subreddit}"
        response = requests.get(url).json()
        
        return response["title"], response["url"]
            
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="reddit",
        description="shows a random reddit meme"
    )
    async def reddit(self, inter:discord.Interaction, subreddit:str):
        await inter.response.defer(thinking=True)
        
        if "r/" in subreddit:
            subreddit = subreddit[2:]
            
        title, image_url = self.get_meme(subreddit=subreddit)
        embed=discord.Embed(
            title=title,
            color=discord.Color.from_rgb(255, 52, 34)
        )
        
        embed.set_image(url=image_url)
        embed.set_footer(text=f"From `r/{subreddit}`")
        
        await inter.followup.send(embed=embed)
        
    @discord.app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @discord.app_commands.user_install()
    @discord.app_commands.command(
        name="bannedsay",
        description="say command for banned people"
    )
    async def bannedsay(self, inter:discord.Interaction, msg:str):
        try:
            await inter.response.defer(ephemeral=True)
            
            channel = inter.channel
            
            if isinstance(inter.channel, discord.DMChannel):
                await channel.send(msg)  # fallback for DMs
            else:
                webhook = self.webhook_cache.get(channel.id)

                if webhook is None:
                    try:
                        avatar_bytes = await inter.user.avatar.read() if inter.user.avatar else None
                    except Exception:
                        avatar_bytes = None

                    webhook = await channel.create_webhook(
                        name=f"bannedsay-{self.client.user.name}",  # static name for reuse
                        avatar=avatar_bytes
                    )
                    self.webhook_cache[channel.id] = webhook

                msg = msg if "@everyone" in msg or "@here" in msg else inter.message.author.mention + "is a fucking sore loser and should khs"
                await webhook.send(msg, username=inter.user.display_name, avatar_url=inter.user.avatar.url if inter.user.avatar else None)

            await inter.followup.send("this is yap ignore this", ephemeral=True)
                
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
        
async def setup(bot:commands.Bot):
    await bot.add_cog(SlashCommands(bot))