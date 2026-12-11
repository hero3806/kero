from datetime import datetime, timezone

import discord

from structs import enum
from structs.emojis import Emojis

class SpotifyActivityContainer(discord.ui.Container):
    
    def progress_bar(self, progress: float, length: int = 15) -> str:
        progress = max(0.0, min(1.0, progress))
        filled = round(progress * length)

        start = Emojis.FILLED_START if filled > 0 else Emojis.EMPTY_START
        end = Emojis.FILLED_END if filled >= length else Emojis.EMPTY_END

        middle = (
            Emojis.FILLED_MID * max(0, filled - 1)
            + Emojis.EMPTY_MID * max(0, length - filled - 1)
        )
        
        return start + middle + end
        
    def format_time(self, ms: int) -> str:
        seconds = ms // 1000
        minutes, seconds = divmod(seconds, 60)
        return f"{minutes}:{seconds:02d}"
    
    def __init__(
        self,
        song_title: str,
        artists: list[str],
        start_time: int,
        duration: int,
        album_image_url: str,
        
        accent_color: int = enum.spotify_green
    ):
        super().__init__(accent_color=accent_color)

        self.title = discord.ui.TextDisplay(f"## {song_title}")
        self.description = discord.ui.TextDisplay(
            f"-# by {', '.join(artists)}"
        )
        
        elapsed = max(0, min(duration, int(datetime.now(timezone.utc).timestamp() * 1000) - start_time))
        progress = elapsed / duration if duration > 0 else 0
        
        self.progress = discord.ui.TextDisplay(
            f"{self.progress_bar(progress)}\n"
            f"-# {self.format_time(elapsed)}                                                                                             {self.format_time(duration)}"
        )

        self.add_item(self.title)
        self.add_item(self.description)
        self.add_item(self.progress)
        self.add_item(discord.ui.Separator())

        self.image = discord.ui.MediaGallery()
        self.image.add_item(media=album_image_url)

        self.add_item(self.image)