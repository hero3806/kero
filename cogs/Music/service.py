import os

from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse

from typing import Literal, Protocol
from dataclasses import dataclass

type SupportedPlatforms = Literal["Spotify", "Billboard", "Genius"]

@dataclass
class Artist:
    name: str
    icon_url: str
    listeners: int | None = None
    
    current_rank: int | None = None
    previous_rank: int | None = None
    peak_rank: int | None = None
    entry_rank: int | None = None
    


class MusicProvider(Protocol):
    def get_artist_chart(self, period: str = "daily") -> list[Artist]:
        ...



class Spotify:
    
    API_URL = "https://spotify-proxy.checkleaked.cc/spotify-data"
    BATCH_SIZE = 10
    
    def __init__(self):
        
        self.headers = {
            "x-rapidapi-key": os.getenv("SPOTIFY_API_KEY")
        }
        
        
    @staticmethod
    def __get_artist_id(uri: str) -> str:
        """Extract an artist ID from a Spotify URI or URL."""

        if uri.startswith("spotify:"):
            return uri.split(":")[-1]

        return urlparse(uri).path.rstrip("/").split("/")[-1]

    def __get_listeners_batch(self, artist_ids: list[str]) -> dict[str, int | None]:
        """Retrieve monthly listeners for multiple artists."""

        response = requests.get(
            f"{self.API_URL}/artist_overview_batch",
            params={
                "ids": ",".join(artist_ids)
            },
            headers=self.headers,
            timeout=15
        )

        response.raise_for_status()

        results = response.json()["results"]

        return {
            result["id"]: (
                result.get("overview", {})
                .get("data", {})
                .get("artist", {})
                .get("stats", {})
                .get("monthlyListeners")
            )
            for result in results
        }
    
    def get_artist_chart(self, period: str = "daily") -> list[Artist]:
        """Retrieve Spotify's global artist chart with monthly listeners."""

        response = requests.get(
            f"{self.API_URL}/top_artists",
            params={
                "period": "daily",
                "country": "global"
            },
            headers=self.headers,
            timeout=15
        )

        response.raise_for_status()

        response_data = response.json()

        # Extract artist IDs from the chart.
        chart_artists = []

        for artist_data in response_data:
            metadata = artist_data["artistMetadata"]
            chart_data = artist_data["chartEntryData"]
            
            artist_uri = (
                metadata.get("artistUri")
                or metadata.get("uri")
                or metadata.get("spotifyUri")
            )

            if not artist_uri:
                raise ValueError(
                    f"Could not find Spotify URI for {metadata['artistName']}"
                )

            chart_artists.append({
                "metadata": metadata,
                "chart_data": chart_data,
                "id": self.__get_artist_id(artist_uri)
            })

        # Fetch monthly listeners in batches.
        artist_ids = [artist["id"] for artist in chart_artists]
        listeners = self.__get_listeners_batch(artist_ids)

        return [
            Artist(
                name=artist["metadata"]["artistName"],
                listeners=listeners.get(artist["id"]),
                icon_url=artist["metadata"]["displayImageUri"],
                current_rank=artist["chart_data"]["currentRank"],
                previous_rank=artist["chart_data"]["previousRank"],
                peak_rank=artist["chart_data"]["peakRank"],
                entry_rank=artist["chart_data"]["entryRank"]
            )
            for artist in chart_artists
        ]
    
class Genius:
    pass
    
class Billboard:
    CHART_URL = "https://www.billboard.com/charts/artist-100/"
    
    def get_artist_chart(self, period: str = "daily") -> list[Artist]:
        response = requests.get(
            self.CHART_URL,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        

        entries = soup.select("ul.o-chart-results-list-row")
        artists = []

        for entry in entries:
            # Extract chart metadata.
            metadata_container = entry.find(
                "li",
                class_="lrv-u-flex@desktop"
            )

            metadata = (
                metadata_container.find_all(
                    "li",
                    class_="o-chart-results-list__item"
                )
                if metadata_container else []
            )

            metadata = [
                item.get_text(strip=True)
                for item in metadata
            ]

            rank = entry.select_one(
                "li.o-chart-results-list__item span"
            )

            name = entry.select_one("h3#title-of-a-story")
            image = entry.select_one("img.c-lazy-image__img")

            if not all((rank, name)):
                continue

            artists.append(
                Artist(
                    name=name.get_text(strip=True),
                    listeners=None,
                    icon_url=image.get("src") if image else None,
                    current_rank=int(rank.get_text(strip=True)),
                    previous_rank = int(metadata[0]) if len(metadata) > 0 and metadata[0].isdigit() else None,
                    peak_rank = int(metadata[1]) if len(metadata) > 1 and metadata[1].isdigit() else None,
                    entry_rank=None
                )
            )

        return artists
        
class MusicService:
    """
    Fetches  all sorts of data related to music and artists.
    
    .. Platforms::
        Spotify, Apple Music, Genius & Billboard
    """
    
    def __init__(self):
        self.providers: dict[str, MusicProvider] = {
            "Spotify": Spotify(),
            "Genius": Genius(),
            "Billboard": Billboard(),
        }
        
    def get_artist_data(self, platform: SupportedPlatforms, period: Literal["Daily", "Weekly", "Monthly"]):
        """
        Parameters
        -----------
        platform: :type:`SupportedPlatforms`
            The platform to fetch data from.
        amount: `int`
            Amount of artists to return.
            
        Returns
        -------
        list[:class:`Artist`]
            The interaction callback data.
        """
        
        provider = self.providers[platform]
        
        return provider.get_artist_chart(period.lower())
        
        
    
    