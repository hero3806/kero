import io
import json
import random
import shlex
import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from imports.resourcefinder import Resource
from discord import app_commands

class ImageModel():
    def __init__(self, attachment: discord.Attachment):
        self.attachment = attachment
        
    def _convert_to_gif(self, image):
        img = Image.open(image)
        buffer = io.BytesIO()
        img.save(buffer, format="GIF")
        buffer.seek(0)
        return buffer
    
    def _get_caption(self):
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
    
    def _generate_album_with_vinyl(self, album_bytes: bytes, placement:str = None, size:str = None) -> io.BytesIO:
        
        vinyl_template_path = Resource.get_image("album")
        
        # Load template
        template = Image.open(vinyl_template_path).convert("RGBA")
        template_width, template_height = template.size
        # Load and crop user image to square
        album = Image.open(io.BytesIO(album_bytes)).convert("RGBA")
        w, h = album.size
        min_dim = min(w, h)
        album = album.crop(((w - min_dim) // 2, (h - min_dim) // 2, (w + min_dim) // 2, (h + min_dim) // 2))
        
        background = Image.new("RGBA", (template_width, template_height), (255, 255, 255, 0))
        background_album = album.copy()
        
        background_album = background_album.resize(size=(91, 91), resample=Image.Resampling.LANCZOS)
        background_album = background_album.filter(ImageFilter.GaussianBlur(radius=2))
        background_album = background_album.rotate(45, expand=True)
        
        bckg_x = 360
        bckg_y = 204
        offset_x = bckg_x - background_album.width // 2
        offset_y = bckg_y - background_album.height // 2
        background.paste(background_album, (offset_x, offset_y), background_album)
        
        # Define actual sleeve placement manually (visually estimated or measured)
        cover_x, cover_y = 68, 61
        cover_size = 285  # measured height of white sleeve in the template
        
        # Resize album image
        album = album.resize((cover_size, cover_size), resample=Image.Resampling.LANCZOS)
        
        # Load and resize parental advisory image
        advisory_path = Resource.get_image("parentaladvisory")
        advisory = Image.open(advisory_path).convert("RGBA")

        size = size.lower() if isinstance(size, str) else "normal"
        size_multiplier = {
            "small": 0.15,
            "normal": 0.25,
            "big": 0.35
        }.get(size, 0.25)
        
        advisory_width = int(cover_size * size_multiplier)
        aspect_ratio = advisory.width / advisory.height
        advisory_height = int(advisory_width / aspect_ratio)
        advisory = advisory.resize((advisory_width, advisory_height), resample=Image.Resampling.LANCZOS)

        # Place in bottom right of the album image
        placement = placement.lower() if placement else "top_right"
        padding = 10

        if placement == "top_left":
            adv_x = padding
            adv_y = padding
        elif placement == "bottom_left":
            adv_x = padding
            adv_y = cover_size - advisory_height - padding
        elif placement == "bottom_right":
            adv_x = cover_size - advisory_width - padding
            adv_y = cover_size - advisory_height - padding
        elif placement == "hidden":
            advisory = None
        else:  # default to bottom_right
            adv_x = cover_size - advisory_width - padding
            adv_y = padding
            
        album.paste(advisory, (adv_x, adv_y), advisory)
        
        # Paste the album cover on the template
        template.paste(album, (cover_x, cover_y), album)
        
        background.paste(template, (0,0), template)
        
        # Save result
        buffer = io.BytesIO()
        background.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer
        
    async def get_caption(self, args: dict) -> io.BytesIO:
        caption_txt = args.get("caption", None)
        
        img_bytes = await self.attachment.read()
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
                    img = img.resize((new_width, new_height), resample=Image.Resampling.LANCZOS)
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
                    caption = self._get_caption()
                    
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
                
                return buffer
            except Exception as e:
                print("error making image: ", e)
                
    async def get_album(self, args: dict):
        try:
            vinyl = args.get("vinyl", None)
            placement = args.get("placement", None)
            size = args.get("size", "normal")
            size = size.lower() if isinstance(size, str) else "normal"
            print("ARGS:", args)
            print("VINYL:", vinyl)
            print("PLACEMENT:", placement)
            print("SIZE:", size)

            img_bytes = await self.attachment.read()

            if vinyl:
                return self._generate_album_with_vinyl(img_bytes, placement, size)
            else:
                img = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
                img_width, img_height = img.size
                min_dim = min(img_width, img_height)
                left = (img_width - min_dim) // 2
                top = (img_height - min_dim) // 2
                right = left + min_dim
                bottom = top + min_dim
                img = img.crop((left, top, right, bottom)).convert("RGBA")

            img_width, img_height = img.size  # Update size after crop

            # Safe resampling fallback
            try:
                resample_mode = Image.Resampling.LANCZOS
            except AttributeError:
                resample_mode = Image.LANCZOS

            # Load and resize advisory image
            advisory_path = Resource.get_image("parentaladvisory")
            advisory = Image.open(advisory_path).convert("RGBA")

            size_multiplier = {
                "small": 0.15,
                "normal": 0.25,
                "big": 0.35
            }.get(size, 0.25)

            advisory_width = int(img_width * size_multiplier)
            aspect_ratio = advisory.width / advisory.height
            advisory_height = int(advisory_width / aspect_ratio)
            advisory = advisory.resize((advisory_width, advisory_height), resample=resample_mode)

            # Placement logic
            padding = 20
            placement = placement.lower() if placement else "top_right"
            print("Placement NEW: ", placement)

            if placement == "top_left":
                advisory_x = padding
                advisory_y = padding
            elif placement == "bottom_right":
                advisory_x = img_width - advisory.width - padding
                advisory_y = img_height - advisory.height - padding
            elif placement == "bottom_left":
                advisory_x = padding
                advisory_y = img_height - advisory.height - padding
            else:  # default to top_right
                print("top_right")
                advisory_x = img_width - advisory.width - padding
                advisory_y = padding

            # Paste advisory image using its alpha channel
            img.paste(advisory, (advisory_x, advisory_y), advisory)

            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)

            return buffer
        except Exception as e:
            print(e)
            
    async def get_gif(self):
        img_bytes = await self.attachment.read()
        
        buffer = self._convert_to_gif(io.BytesIO(img_bytes))
        
        return buffer
        
class Images(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.options = ["caption", "togif", "album"]
                
    def parse_args(self, arg_str):
        if not arg_str:
            return {}
        tokens = shlex.split(arg_str)  # Handles quotes and spacing properly
        args = {}
        key = None
        for token in tokens:
            if token.startswith('--'):
                key = token[2:]
                args[key] = True  # default to True in case it's a flag like --vinyl
            elif key:
                args[key] = token
                key = None
        return args

    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="image",
        description="Generates a meme, album, or gif image."
    )
    @app_commands.describe(
        mode="The type of image to generate",
        vinyl="Use vinyl effect (for album)",
        placement="Where to place the parental advisory label",
        size="Size of the advisory label",
        caption="Custom caption (for caption mode)"
    )
    @app_commands.choices(
        mode=[
            app_commands.Choice(name="caption", value="caption"),
            app_commands.Choice(name="album", value="album"),
            app_commands.Choice(name="togif", value="togif")
        ],
        placement=[
            app_commands.Choice(name="top_left", value="top_left"),
            app_commands.Choice(name="top_right", value="top_right"),
            app_commands.Choice(name="bottom_left", value="bottom_left"),
            app_commands.Choice(name="bottom_right", value="bottom_right"),
            app_commands.Choice(name="hidden", value="hidden")
        ],
        size=[
            app_commands.Choice(name="small", value="small"),
            app_commands.Choice(name="normal", value="normal"),
            app_commands.Choice(name="big", value="big")
        ]
    )
    async def slashimage(
        self,
        inter: discord.Interaction,
        mode: app_commands.Choice[str],
        attachment: discord.Attachment,
        vinyl: bool = False,
        placement: app_commands.Choice[str] = None,
        size: app_commands.Choice[str] = None,
        caption: str = None
    ):
        try:
            args = {
                "vinyl": vinyl or None,
                "placement": placement.value if placement else None,
                "size": size.value if size else None,
                "caption": caption or None
            }
            
            img_model = ImageModel(attachment)
            await inter.response.defer(thinking=True)
            
            if mode.value== "caption":
                print("[KERO] Caption Parameter chosen")
                buffer = await img_model.get_caption(args)
                await inter.followup.send(file=discord.File(fp=buffer, filename="caption.png"))
                return
            
            elif mode.value == "togif":
                print("[KERO] togif Parameter chosen")
                buffer = await img_model.get_gif()
                await inter.followup.send(file=discord.File(fp=buffer, filename="kero.gif"))
                return
            
            elif mode.value == "album":
                print("[KERO] Album Parameter chosen")
                buffer = await img_model.get_album(args)
                await inter.followup.send(file=discord.File(fp=buffer, filename="album.png"))
                return
            
            else:
                await inter.followup.send(
                    "Invalid mode selected.", ephemeral=True
                )
                return
        except Exception as e:
            await inter.followup.send("ERROR: ", e)
        

    @commands.command()
    async def image(self, ctx:commands.Context, mode,*, args: str = None):
        try:
            print("[KERO] RAW mode:", mode)
            print("[KERO] RAW args:", args)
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
            
            
            img_model = ImageModel(attachment)
            if mode == "caption":
                print("[KERO] Caption Parameter chosen")
                parsed_args = self.parse_args(args)
                buffer = await img_model.get_caption(parsed_args)
                await ctx.send(file=discord.File(fp=buffer, filename="caption.png"))
                
            elif mode == "togif":
                print("[KERO] togif Parameter chosen")
                buffer = await img_model.get_gif()
                await ctx.send(file=discord.File(fp=buffer, filename="kero.gif"))
                
            elif mode == "album":
                print("[KERO] Album Parameter chosen")
                parsed_args = self.parse_args(args)
                buffer = await img_model.get_album(parsed_args)
                await ctx.send(file=discord.File(fp=buffer, filename="album.png"))
            else:
                await ctx.send(f"This is not an option!\n\nCurrent Options: `{', '.join(option for option in self.options)}`")
        except Exception as e:
            print(e)
                    
        
        
async def setup(bot: commands.Bot):
    await bot.add_cog(Images(bot))
