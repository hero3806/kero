import aiohttp
import asyncio

from io import BytesIO
from PIL import Image


class ColorExtractor:
    def __init__(self, session: aiohttp.ClientSession):
        self.session = session
        self.cache: dict[str, int] = {}

    async def get_color(self, url: str) -> int:
        if url in self.cache:
            return self.cache[url]

        async with self.session.get(url) as response:
            response.raise_for_status()
            image_data = await response.read()

        color = await asyncio.to_thread(
            self._extract_color,
            image_data
        )

        # Keep the cache bounded.
        if len(self.cache) >= 512:
            self.cache.pop(next(iter(self.cache)))

        self.cache[url] = color
        return color

    @staticmethod
    def _extract_color(image_data: bytes) -> int:
        image = Image.open(BytesIO(image_data)).convert("RGB")
        image.thumbnail((32, 32))

        colors = image.quantize(colors=8).convert("RGB").getcolors(1024)
        dominant = max(colors, key=lambda x: x[0])[1]

        return (
            (dominant[0] << 16)
            | (dominant[1] << 8)
            | dominant[2]
        )