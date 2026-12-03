import discord

from structs.UI.Containers.Pagination.container import PaginationContainer
from .types import Result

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
        