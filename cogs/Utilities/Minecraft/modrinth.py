import discord
import math

from structs import enum
from structs.emojis import Emojis
from structs.UI.Containers.Pagination.container import PaginationContainer

class ModsPage(PaginationContainer):
    def __init__(self, mods: list[dict]):
        super().__init__(
            data=mods,
            page_size=4,
            accent_color=enum.modrinth_green
        )
    
    @staticmethod
    def format_number(value: int) -> str:
        suffixes = (
            (1_000_000_000, "B"),
            (1_000_000, "M"),
            (1_000, "K"),
        )

        for divisor, suffix in suffixes:
            if value >= divisor:
                formatted = value / divisor
                return f"{formatted:.1f}".rstrip("0").rstrip(".") + suffix

        return str(value)
    
    def render_page(self):
        components = []
        
        mods = self.paginator.current_page
        
        for mod in mods:
            components.append(
                discord.ui.Section(
                    discord.ui.TextDisplay(f"## {mod['title']}"),   # Title
                    discord.ui.TextDisplay(mod['description']),     # Description
                    discord.ui.TextDisplay(                         # Likes and Downloads
                        f":heart: `{self.format_number(mod['follows'])}`  "
                        f"{Emojis.DOWNLOAD} `{self.format_number(mod['downloads'])}`"
                    ),
                    accessory=discord.ui.Thumbnail(mod["icon_url"])
                )
            )
            
            components.append(
                discord.ui.ActionRow(
                    discord.ui.Button(
                        label="View on Modrinth",
                        style=discord.ButtonStyle.link, 
                        url=f"https://modrinth.com/mod/{mod['slug']}"
                    )
                )
            )
            
            components.append(discord.ui.Separator())
            
        return components