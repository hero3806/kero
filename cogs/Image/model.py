import io
import random
from PIL import Image, ImageDraw, ImageFont
import discord

from .utils.convert import get_image_bytes
from structs.json import JSON
from structs import resource

FONT_CACHE = {}

class Model:
    
    def __init__(self, attachment: discord.Attachment):
        self.attachment = attachment
    
    @classmethod
    def convert_to_gif(cls, image):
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
    
    def _get_font(self, font_name, size):
        key = (font_name, size)
        if key not in FONT_CACHE:
            font_path = resource.get_font(font_name)
            FONT_CACHE[key] = ImageFont.truetype(font_path, size)
        return FONT_CACHE[key]
    
    def _get_caption(self):
        captions = JSON("resources/json/captions.json")

        return random.choice(captions.json["captions"])
    
    def _get_allignment(self, caption: str):
        if not caption.startswith("{"):
            return "center"
        
        end = caption.find("}")
        if end == -1:
            return "center"

        return caption[1:end]
    
    def _parse_caption(self, caption: str):
        caption = caption.lstrip()
        alignment = self._get_allignment(caption)
        
        if caption.startswith("{"):
            end = caption.find("}")
            if end != -1:
                return caption[1:end], caption[end+1:].lstrip()
        
        return alignment, caption

    async def generate_caption_image(self, caption_arg:str = None):
        alignment, caption = self._parse_caption(caption_arg if caption_arg else self._get_caption())
        
        bytes = await get_image_bytes(self.attachment)
        
        with Image.open(bytes) as img:
            img_width, img_height = img.size
            
            # Enlarge small images if needed
            min_width = 500
            min_height = 500
            scale_factor = max(min_width / img_width, min_height / img_height, 1)

            new_width = int(img_width * scale_factor)
            new_height = int(img_height * scale_factor)

            box_height = new_height // 3
            bottom_height = new_height - box_height

            img = img.resize((new_width, bottom_height), Image.Resampling.LANCZOS)

            # Create a new blank image
            final_img = Image.new("RGB", (new_width, new_height), (255, 255, 255))

            # Paste resized image at the bottom
            final_img.paste(img, (0, box_height))
            img_width, img_height = final_img.size

            # Draw on final image
            draw = ImageDraw.Draw(final_img)

            # Draw white rectangle at top
            draw.rectangle([(0, 0), (img_width, box_height)], fill=(255, 255, 255))

            # Wrap text if necessary
            def wrap_text(text, max_width):
                words = text.split()
                lines = []
                current = ""

                for word in words:
                    test = f"{current} {word}".strip()
                    bbox = draw.textbbox((0, 0), test, font=font)
                    width = bbox[2] - bbox[0]
                    if width <= max_width:
                        current = test
                    else:
                        lines.append(current)
                        current = word
                if current:
                    lines.append(current)
                return lines

            # Dynamically scale font size to fit width
            max_width = img_width * 0.95
            font_size = int(box_height * 0.4)

            while font_size > 10:
                font = self._get_font("Meme", font_size)

                def get_text_size(text):
                    bbox = draw.textbbox((0, 0), text, font=font)
                    return bbox[2] - bbox[0], bbox[3] - bbox[1]

                wrapped_lines = wrap_text(caption, max_width)
                line_sizes = [get_text_size(line) for line in wrapped_lines]

                total_text_height = sum(h for _, h in line_sizes) + (len(line_sizes) - 1) * 10

                # Check if text fits in the box
                if total_text_height <= box_height:
                    break

                font_size -= 2

            # final font after scaling
            font = self._get_font("Meme", font_size)

            line_spacing = 10

            # Draw each line centered
            current_y = (box_height - total_text_height) / 2
            for (line, (text_width, text_height)) in zip(wrapped_lines, line_sizes):
                if alignment == "left":
                    text_x = 10
                elif alignment == "right":
                    text_x = img_width - text_width - 10
                else:  # center
                    text_x = (img_width - text_width) / 2

                draw.text((text_x, current_y), line, font=font, fill=(0, 0, 0))
                current_y += text_height + line_spacing

            # Save final image
            buffer = io.BytesIO()
            final_img.save(buffer, format="PNG")
            buffer.seek(0)
            
            return buffer
        
    