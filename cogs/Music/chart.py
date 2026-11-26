import discord

from structs.emojis import Emojis

from .service import Artist
from structs.UI.Containers.Pagination.container import PaginationContainer

class ChartPage(PaginationContainer):
    def __init__(self, artist_data: list[Artist]):
        super().__init__(
            data = artist_data,
        )
        
    def render_page(self):
        current_page : list[Artist] = self.paginator.current_page
        
        components = []
        
        
        for artist in current_page:
            
            
            current_rank = artist.current_rank
            previous_rank = artist.previous_rank
            peak_rank = artist.peak_rank
            
            rank_emoji = str(current_rank) + "."
            
            if current_rank == 1:
                rank_emoji = ":first_place:"
            elif current_rank == 2:
                rank_emoji = ":second_place:"
            elif current_rank == 3:
                rank_emoji = ":third_place:"
                
                
            rank_text = ""
            if previous_rank is None:
                rank_text = f"`{current_rank}` :new:"
            elif current_rank < previous_rank:
                rank_text = f"{Emojis.CHART_UP} `{current_rank}`"
            elif current_rank > previous_rank:
                rank_text = f"{Emojis.CHART_DOWN} `{current_rank}`"
            else:
                rank_text = f"{Emojis.CHART_NOCHANGE} `{current_rank}`"
            
            description_lines = [
                f"### {rank_text}",
                f"`PEAK:` {peak_rank}",
            ]

            if artist.entry_rank is not None:
                description_lines.append(f"`ENTRY:` {artist.entry_rank}")

            if previous_rank is not None:
                description_lines.append(f"`PREV:` {previous_rank}")

            if artist.listeners is not None:
                description_lines.append(f"`Listeners:` {artist.listeners:,}")

            description = discord.ui.TextDisplay(
                "\n".join(description_lines)
            )
            
            name = discord.ui.TextDisplay(f"# {rank_emoji} {artist.name}")
            description = discord.ui.TextDisplay(
                "\n".join(description_lines)
            )
            
            section = discord.ui.Section(
                name, description,
                accessory=discord.ui.Thumbnail(artist.icon_url)
            )
            
            components.append(section)
            components.append(discord.ui.Separator())
            
        return components