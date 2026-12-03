import os
from urllib.parse import urlparse

import requests

from ..dataclasses import Artist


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