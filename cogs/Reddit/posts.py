import pprint

import asyncpraw
import os

class Posts:
    
    def __init__(self, subreddit: str):
        self.subreddit = self._parse_subreddit(subreddit)
        self.author_cache = {}
        self.RedditAPI = asyncpraw.Reddit(
            client_id= os.getenv("CLIENT_ID"),
            client_secret= os.getenv("CLIENT_SECRET"),
            user_agent= "redditFM Discord Bot by u/WhoTheHeckIsHero"
        )
  
        
    def _parse_subreddit(self, subreddit: str):
        return subreddit.removeprefix("r/")
    
    async def get_author(self, redditor):
        if not redditor:
            return None

        name = redditor.name

        if name in self.author_cache:
            return self.author_cache[name]

        try:
            await redditor.load()

            author = {
                "name": redditor.name,
                "icon_img": redditor.icon_img,
                "snoovatar_img": redditor.snoovatar_img,
                "total_karma": redditor.total_karma,
                "created_utc": redditor.created_utc,
            }

            self.author_cache[name] = author
            return author

        except Exception as e:
            print(f"[REDDITFM] Author lookup failed: {e}")
            return {"name": name}
    
    async def __parse_posts(self, posts: dict, amount: int, nsfw: bool = False):
        results = []
        
        async for post in posts:
                        
            if post.stickied:
                continue
            if post.over_18 and not nsfw:
                continue

            image_urls = []

            # Single image
            if post.url.lower().endswith(("jpg", "png", "gif", "jpeg", "webp")):
                image_urls.append(post.url)

            # Gallery (multiple images)
            elif hasattr(post, "gallery_data") and post.gallery_data and post.media_metadata:
                for item in post.gallery_data["items"]:
                    media_id = item["media_id"]
                    meta = post.media_metadata.get(media_id)
                    if meta and "s" in meta:
                        image_urls.append(meta["s"]["u"].replace("&amp;", "&"))
                        
            is_text = post.is_self and post.selftext.strip()

            if not image_urls and not is_text:
                continue
            
            author = await self.get_author(post.author)
            
            results.append({
                "title": post.title,
                "images": image_urls or None,
                "text": post.selftext if is_text else None,
                "subreddit": post.subreddit.display_name,
                "link": f"https://reddit.com{post.permalink}",
                "ups": post.score,
                "author": author
            })
            
            if len(results) >= amount:
                break
        
        if len(results) == 0:
            return [{
                "title": "Post Not Found",
                "images": ["https://i.ibb.co/KJXWWmk/Untitled-32.png"],  # Placeholder image
                "link": f"https://www.youtube.com/watch?v=dQw4w9WgXcQ&list=RDdQw4w9WgXcQ&start_radio=1&pp=ygUJcmljayByb2xsoAcB",
                "author": "user",
                "ups": 0,
                "error": f"No Available Posts!",
                "subreddit": "unknown"
            }]
            
        #pprint.pprint(results)
        return results
                    
    async def get_posts(self, amount: int = 10, filter="hot", nsfw: bool = False):
        try:
            sub = await self.RedditAPI.subreddit(self.subreddit)
            
            if filter == "top":
                posts = sub.top(limit=25, time_filter="week")
            elif filter == "new":
                posts = sub.new(limit=25)
            else: # hot
                posts = sub.hot(limit=25)
                
            parsed = await self.__parse_posts(posts, amount, nsfw)
            
            return parsed            
        except Exception as e:
            print(e)    
            
    async def close(self):
        await self.RedditAPI.close()