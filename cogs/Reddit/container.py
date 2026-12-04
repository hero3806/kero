
from datetime import datetime, timezone
import html

from dateutil.relativedelta import relativedelta
import discord
import requests

from .linkbutton import LinkButton
from structs.UI.Containers.Pagination.container import PaginationContainer
from structs import enum
from structs.emojis import Emojis


class Container(PaginationContainer):
    def __init__(self, posts: list[dict]):
        super().__init__(
            data=posts,
            page_size=1,
            accent_color=enum.reddit_color
        )
    
    def parse_unix(self, unix):
        if unix is None:
            return "Unknown"
        created_date = datetime.fromtimestamp(unix, tz=timezone.utc)
        now = datetime.now(timezone.utc)

        delta = relativedelta(now, created_date)

        result = f"{delta.years} years, {delta.months} months, {delta.days} days ago"
        
        return result
    
    def safe_icon(self, url: str | None):
        if not url:
            return "https://www.redditstatic.com/avatars/defaults/v2/avatar_default_1.png"
        return html.unescape(url)
    
    def render_page(self):
        components = []
        
        posts = self.paginator.current_page
        
        for post in posts:
            
            author_details = post.get("author")
            author_name = author_details.get("name") or "[deleted]"
            author_url = f"https://www.reddit.com/user/{author_name}/"
            created = author_details.get('created_utc')
            icon_url = (
                author_details.get("icon_img")
                or author_details.get("snoovatar_img")
            )
            
            # User Details
            components.append(
                discord.ui.Section(
                    discord.ui.TextDisplay(
                        f"## {Emojis.POINT} [u/{author_name}]({author_url})\n"
                        f"{Emojis.UPVOTE} - `{author_details.get('total_karma', "N/A")}`\n"
                        f"{Emojis.CLOCK} - `{self.parse_unix(created)}`"
                    ),
                    accessory=discord.ui.Thumbnail(self.safe_icon(icon_url))
                )
            )
            components.append(discord.ui.Separator())
            
            # Post
            components.append(
                discord.ui.Section(
                    discord.ui.TextDisplay(f"## {post['title']}"),
                    accessory=LinkButton(url=post["link"])
                )
            )
            
            if post.get("text"):
                components.append(discord.ui.TextDisplay(post.get("text")))
            
            if post.get("images"):
                image_gallery = discord.ui.MediaGallery()
                for image in post.get("images")[:10]:
                    image_gallery.add_item(media=image)
                    
                components.append(image_gallery)
            
            components.append(discord.ui.Separator())
            
            # Footer & Upvotes:
            components.append(
                discord.ui.TextDisplay(
                    f"### {Emojis.UPVOTE} `{post.get("ups", 0)}`\n"
                    f"From `r/{post.get('subreddit', None)}`"
                )
            )
        
        return components