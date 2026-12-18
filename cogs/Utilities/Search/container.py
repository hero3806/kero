import discord

from structs import enum
from structs.UI.Containers.Pagination.container import PaginationContainer
from .types import Result, Video

class SearchResults(PaginationContainer):
    def __init__(self, results: list[Result]):
        super().__init__(
            data=results
        )
        
    def render_page(self):
        current : list[Result] = self.paginator.current_page
        components = []
        
        for result in current:
            
            link_text = discord.ui.TextDisplay(
                f"**{result.link_title}**\n-# {result.link_url}"
            )
            
            link_info = discord.ui.TextDisplay(
                f"## [{result.link_title}]({result.link_url})\n{result.description}"
            )
            
            section = discord.ui.Section(
                link_text, link_info,
                accessory=discord.ui.Thumbnail(result.icon_url)
            )
            
            
            components.append(section)
            components.append(discord.ui.Separator())
            
        return components
        
        
class MedalVideo(discord.ui.Container):
    def __init__(self, video: Video):
        super().__init__(
            accent_color=enum.medal_yellow
        )
        
        self.title = discord.ui.TextDisplay(f"## {video.title}\n-# by `{video.author}`")
        self.media_gallery = discord.ui.MediaGallery()
        
        self.media_gallery.add_item(media=video.url)
        
        self.add_item(self.title)
        self.add_item(self.media_gallery)