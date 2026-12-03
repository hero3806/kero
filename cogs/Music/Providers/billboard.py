from bs4 import BeautifulSoup
import requests

from ..dataclasses import Artist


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