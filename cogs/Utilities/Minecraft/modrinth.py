import discord
import math

from structs import enum
from structs.emojis import Emojis

class ControllerActionRow(discord.ui.ActionRow):
    def __init__(self, mods: list[dict]):
        self.page = 0
        self.max = 4 # Max projects per page
        
        self.mods = mods
        
        super().__init__(id=1337) # ID to identify action row
        
        self.refresh_buttons()
            
    
    # Function Shortner
    def refresh(self):
        self.refresh_buttons()
        self.refresh_container()
        
        
    def refresh_buttons(self):
        total_pages = self.get_max_pages()

        for item in self.children:
            if item.label in ("<<", "<"):
                item.disabled = self.page == 0
            elif item.label in (">", ">>"):
                item.disabled = self.page >= total_pages - 1
    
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
    
    def refresh_container(self):
        container : discord.ui.Container = self.parent
        
        if not isinstance(container, discord.ui.Container):
            print("[UTILITIES.MINECRAFT.MODRINTH.CONTAINER] Container is null.")
            return
        
        container.clear_items()
        
        start = self.page * self.max
        page_mods = self.mods[start : start + self.max]
        
        
        for mod in page_mods:
            container.add_item(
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
            
            container.add_item(
                discord.ui.ActionRow(
                    discord.ui.Button(
                        label="View on Modrinth",
                        style=discord.ButtonStyle.link, 
                        url=f"https://modrinth.com/mod/{mod['slug']}"
                    )
                )
            )
            
            container.add_item(discord.ui.Separator())
            
        container.add_item(self)
        container.add_item(discord.ui.TextDisplay(f"Page {self.page+1}/{self.get_max_pages()}"))
        
        
    def get_max_pages(self) -> int:
        return max(1, math.ceil(len(self.mods) / self.max))
        
    @discord.ui.button(label="<<", style=discord.ButtonStyle.blurple, disabled=True)
    async def first_page(self, inter: discord.Interaction, button: discord.ui.Button):
        self.page = 0
        self.refresh()
        
        await inter.response.edit_message(view=self.view)
        
    @discord.ui.button(label="<", style=discord.ButtonStyle.blurple, disabled=True)
    async def prev_page(self, inter: discord.Interaction, button: discord.ui.Button):
        if self.page > 0:
            self.page -= 1
            self.refresh()
            
            await inter.response.edit_message(view=self.view)
            
    @discord.ui.button(label=">", style=discord.ButtonStyle.blurple)
    async def next_page(self, inter: discord.Interaction, button: discord.ui.Button):
        if self.page < self.get_max_pages() - 1:
            self.page += 1
            self.refresh()
            await inter.response.edit_message(view=self.view)
            
    @discord.ui.button(label=">>", style=discord.ButtonStyle.blurple)
    async def last_page(self, inter: discord.Interaction, button: discord.ui.Button):
        self.page = self.get_max_pages() - 1
        self.refresh()
            
        await inter.response.edit_message(view=self.view)

class ModsPage(discord.ui.Container):
    def __init__(self, mods: list[dict]):
        self.controller = ControllerActionRow(mods)

        super().__init__(
            self.controller,
            accent_color=enum.modrinth_green,
        )

        self.controller.refresh_container()
        