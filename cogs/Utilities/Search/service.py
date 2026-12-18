import re
from urllib.parse import urlparse

import aiohttp
from ddgs import DDGS

from .types import Result
from .types import Video

class SearchService:
    def __init__(self):
        self.session : aiohttp.ClientSession = None
        
    async def load(self):
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=20)
        )
    
    async def close(self):
        await self.session.close()
    
    def search_duckduckgo(self, query: str, limit: int = 8) -> list[Result]:
        with DDGS() as ddgs:
            results = ddgs.text(query, max_results=limit+1,safesearch="off", timelimit="y", page=3, backend="auto")

        return [
            Result(
                title=result["title"],
                description=result["body"],
                link_title=result["title"],
                link_url=result["href"],
                icon_url=(
                    f"https://www.google.com/s2/favicons"
                    f"?domain={urlparse(result["href"]).netloc}&sz=64"
                ),
            )
            for result in results
        ]
        

    async def get_medal_video(self, url: str) -> Video:
        parsed = urlparse(url)

        if parsed.hostname not in ("medal.tv", "www.medal.tv"):
            return ""

        match = re.search(r"/clips?/([^/?]+)", parsed.path)

        if not match:
            return Video(error="Couldn't find a Medal clip ID.")

        clip_id = match.group(1)

        api_url = f"https://medal.tv/api/content/{clip_id}"

        try:
            async with self.session.get(api_url) as response:
                if response.status != 200:
                    return Video(error="Couldn't retrieve this Medal clip.")

                data = await response.json(content_type=None)

            title = data.get("contentTitle", "Untitled")
            video_url = data.get("contentUrl")
            
            user_info = data.get("poster")
            author_name = user_info.get("displayName")

            # Fall back to Medal's social video redirect.
            if not video_url or "privacy-protected-guest" in video_url:
                social_url = f"{api_url}/socialVideoUrl"

                async with self.session.get(
                    social_url,
                    allow_redirects=True
                ) as response:
                    if response.status != 200:
                        return Video(url="Couldn't retrieve the URL")

                    video_url = str(response.url)

            if not video_url.startswith("https://"):
                return Video(error="Invalid video URL returned by Medal.")

            return Video(title=title, url=video_url, author=author_name)

        except (aiohttp.ClientError, TimeoutError, ValueError) as error:
            return Video(error=f"Medal API error: `{error}`")