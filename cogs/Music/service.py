from typing import Literal, Protocol

from .dataclasses import Artist, Song

from .Providers.spotify import Spotify
from .Providers.billboard import Billboard
from .Providers.genius import Genius

type SupportedPlatforms = Literal["Spotify", "Billboard", "Genius"]

class MusicProvider(Protocol):
    def get_artist_chart(self, period: str = "daily") -> list[Artist]:
        ...
        
    def get_song_chart(self, period: str = "daily") -> list[Song]:
        ...

        
class MusicService:
    """
    Fetches  all sorts of data related to music and artists.
    
    Parameters
    -----------
    platform: :type:`SupportedPlatforms`
        The platform to fetch data from.
            
    .. Platforms::
        Spotify, Apple Music, Genius & Billboard
    """
    
    def __init__(self, platform: SupportedPlatforms):
        self._providers: dict[str, MusicProvider] = {
            "Spotify": Spotify(),
            "Genius": Genius(),
            "Billboard": Billboard(),
        }
        
        self.provider = self._providers[platform]
        
    def get_artist_chart(self, period: Literal["Daily", "Weekly", "Monthly"]):
        """
        Parameters
        -----------
        period: :type:`Literal['Daily', 'Weekly', 'Monthly']`
            Time period of the chart
            
        Returns
        -------
        `List[` :class:`Artist` `]`
            The interaction callback data.
        """
        return self.provider.get_artist_chart(period.lower())
        
    def get_song_chart(self, period: Literal["Daily", "Weekly", "Monthly", "All Time"]):
        """
        Parameters
        -----------
        period: :type:`Literal['Daily', 'Weekly', 'Monthly', 'All Time']`
            Time period of the chart
            
        Returns
        -------
        `List[` :class:`Song` `]`
            The interaction callback data.
        """
        
        return self.provider.get_song_chart(period)