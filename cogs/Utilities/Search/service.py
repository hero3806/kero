from urllib.parse import urlparse

from ddgs import DDGS

from .types import Result


class SearchService:
    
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
        
        
        

"""

"""
