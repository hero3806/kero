import traceback

import discord

from structs import enum
from structs.emojis import Emojis
from structs.UI.Containers.Pagination.container import PaginationContainer

from . import service as Modrinth

LOADER_MAP = {
    "fabric": Emojis.FABRIC,
    "neoforge": Emojis.NEOFORGE,
    "forge": Emojis.FORGE,
    "quilt": Emojis.QUILT,
    "embedded": Emojis.FILE
}

def format_number(value: int) -> str:
    #if not isinstance(value, (int, float)):
    #    return str(value) if value is not None else "N/A"
    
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

def get_loader_emojis(loaders: list):
    emojis: str = ""
    
    for loader in loaders:
        emoji = LOADER_MAP.get(loader)
        if emoji:
            emojis += emoji + " "
            
            
    return emojis
    

class ViewModsButton(discord.ui.Button):
    def __init__(self, modpack: dict):
        super().__init__(
            label="View all Mods"
        )
        
        self.modpack = modpack
        
    async def callback(self, inter: discord.Interaction):
        mods = await Modrinth.get_mods(modpack=self.modpack)

        project_ids = list(dict.fromkeys(
            mod["project_id"]
            for mod in mods
            if mod.get("project_id")
        ))

        projects = await Modrinth.get_projects(project_ids)
        
        # local mods
        local_mods = [
            {
                "title": mod["file_name"],
                "loaders": ["embedded"],
                "description": "-# __Embedded file__",
                "followers": None,
                "downloads": None,
                "icon_url": "https://i.ibb.co/bcs9PB4/missing.png",
                "slug": None,
                "project_type": None,
                "is_local": True
            }
            for mod in mods
            if not mod.get("project_id")
        ]
        
        projects.extend(local_mods)
        
        view = discord.ui.LayoutView()
        container = ModpackModsPage(self.modpack, projects)
        
        view.add_item(container)
        
        await inter.response.send_message(view=view)
    

class ProjectsPage(PaginationContainer):
    def __init__(self, projects: list[dict]):
        super().__init__(
            data=projects,
            page_size=4,
            accent_color=enum.modrinth_green
        )
    
    def render_page(self):
        components = []
        
        projects = self.paginator.current_page
        
        for project in projects:
            components.append(
                discord.ui.Section(
                    discord.ui.TextDisplay(
                        f"## {project['title']}\n"                                      # Title
                        f"-# Supports: {get_loader_emojis(project['categories'])}\n"    # supported loaders
                        f"{project['description']}\n"                                   # Description
                        f":heart: `{format_number(project['follows'])}`  "              # Likes and Downloads
                        f"{Emojis.DOWNLOAD} `{format_number(project['downloads'])}`"
                    ),
                    accessory=discord.ui.Thumbnail(project["icon_url"] or "https://i.ibb.co/bcs9PB4/missing.png")
                )
            )
            
            buttons = []
            buttons.append(
                discord.ui.Button(
                    label="View on Modrinth",
                    style=discord.ButtonStyle.link, 
                    url=f"https://modrinth.com/mod/{project['slug']}"
                )
            )
            
            if project["project_type"] == "modpack":
                buttons.append(ViewModsButton(modpack=project))
            
            components.append(discord.ui.ActionRow(*buttons))
            components.append(discord.ui.Separator())
            
        return components

    
class ModpackModsPage(PaginationContainer):
    def __init__(self, modpack: dict, projects: list[dict]):
        self.modpack = modpack
        
        super().__init__(
            data=projects,
            page_size=3,
            accent_color=enum.modrinth_green
        )
        
    
    def render_page(self):
        components = []
        
        mods = self.paginator.current_page
        
        components.append(
            discord.ui.Section(
                discord.ui.TextDisplay(f"## {Emojis.STAR} __{self.modpack["title"]}__\n{self.modpack["description"]}"),
                accessory=discord.ui.Thumbnail(media=self.modpack["icon_url"])
            )
        )
        
        components.append(discord.ui.Separator())
        components.append(discord.ui.Separator())
        
        for mod in mods:
            
            text = (
                f"## {mod['title']}\n"                                      # Title
                f"-# Supports: {get_loader_emojis(mod['loaders'])}\n"       # supported loaders
                f"{mod['description']}\n"                                   # Description
            )
            
            if not mod.get("is_local"):
                text += (
                    f":heart: `{format_number(mod['followers'])}`  "        # Likes and Downloads
                    f"{Emojis.DOWNLOAD} `{format_number(mod['downloads'])}`"
                )
            
            components.append(
                discord.ui.Section(
                    discord.ui.TextDisplay(text),
                    accessory=discord.ui.Thumbnail(mod["icon_url"])
                )
            )
            
            if not mod.get("is_local"):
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