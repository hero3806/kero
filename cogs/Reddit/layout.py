from builtins import len
from datetime import datetime, timezone
import html
import traceback

from dateutil.relativedelta import relativedelta
import discord
import requests

from structs.emojis import Emojis

from .container import Container
from .linkbutton import LinkButton

class Layout(discord.ui.LayoutView):
    
    def __init__(self, posts: dict):
        super().__init__(timeout=1200)
        self.container = Container()
        self.posts = posts
        self.page = 0
                
        # Create ActionRow
        self.controls = discord.ui.ActionRow()

        # Create buttons
        self.first_btn = discord.ui.Button(label="<<", style=discord.ButtonStyle.blurple, disabled=True)
        self.prev_btn  = discord.ui.Button(label="<",  style=discord.ButtonStyle.blurple, disabled=True)
        self.next_btn  = discord.ui.Button(label=">",  style=discord.ButtonStyle.blurple)
        self.last_btn  = discord.ui.Button(label=">>", style=discord.ButtonStyle.blurple)

        self.first_btn.callback = self.first_cb
        self.prev_btn.callback = self.prev_cb
        self.next_btn.callback = self.next_cb
        self.last_btn.callback = self.last_cb
        
        # Add buttons to ActionRow
        self.controls.add_item(self.first_btn)
        self.controls.add_item(self.prev_btn)
        self.controls.add_item(self.next_btn)
        self.controls.add_item(self.last_btn)

        self.add_item(self.container)  # layout
        self.add_item(self.controls)   # buttons directly in the view
        
        #self.render_embed(posts[0])

        if len(posts) <= 1:
            self.next_btn.disabled = True
            self.last_btn.disabled = True

        if len(posts) <= 1:
            for child in self.controls.children:
                if isinstance(child, discord.ui.Button) and child.label in (">", ">>"):
                    child.disabled = True
        
    
    def get_author_details(self, author):
        try:
            response = requests.get(f"https://www.reddit.com/user/{author}/about.json", headers={"User-Agent": "kero-bot"})
            
            if response.status_code != 200:
                return {"name": author}  # fallback to just the name
            
            data = response.json().get("data", {})
            return data
        
        except Exception:
            print("[REDDITFM] An error occured loading author details.")
            return {"name": author, "error": "An error occured loading author details."}
        
    def parse_unix(self, unix):
        created_date = datetime.fromtimestamp(unix, tz=timezone.utc)
        now = datetime.now(timezone.utc)

        delta = relativedelta(now, created_date)

        result = f"{delta.years} years, {delta.months} months, {delta.days} days ago"
        
        return result

    def safe_icon(self, url: str | None):
        if not url:
            return "https://www.redditstatic.com/avatars/defaults/v2/avatar_default_1.png"
        return html.unescape(url)
    
    async def render_embed(self, post: dict):
        try:
            print("Rendering")
            if post.get("error"):
                self.container.accent_color = discord.Color.red()
                
            
            author_details = self.get_author_details(post.get("author"))
            
            if author_details.get("error"):
                post["error"] = author_details["error"]
                
            sub_url = author_details.get("subreddit", {}).get("url", "")
            karma = author_details.get("total_karma", "N/A")
            created = author_details.get("created_utc")

            created_text = self.parse_unix(created) if created else "Unknown"
            
            user_details_content = f"## {Emojis.POINT} [u/{author_details['name'] or '[deleted]'}](https://reddit.com{sub_url})\n"
            user_details_content += f"{Emojis.UPVOTE} - `{karma}`\n"
            user_details_content += f"{Emojis.CLOCK} - `{created_text}`"
            
            self.container.author.children[0].content = user_details_content
            self.container.author.accessory = discord.ui.Thumbnail(
                media=self.safe_icon(author_details.get("icon_img"))
            )
            
            self.container.title.children[0].content = f"## {post['title']}"

            if post.get("link", None):
                print("Link valid")
                self.container.title.accessory = LinkButton(post["link"])
            else:
                print("Link not valid")
                self.container.title.accessory = discord.ui.TextDisplay("")
                
            self.container.images.clear_items()  # clear previous images

            self.container.sep2.visible = False # just incase images aren't here
            
            if post["images"]:
                for image in post["images"][:10]:  # max 10 images
                    print("Images found")
                    self.container.images.add_item(media=image)
                if self.container.images not in self.container.children:
                    self.container.add_item(self.container.images)
                
                self.container.sep2.visible = True
                
            elif self.container.images in self.container.children:
                
                self.container.remove_item(self.container.images)

            if post["images"] and self.container.images not in self.container.children:
                self.container.add_item(self.container.images)
            
            if self.container.upvotes in self.container.children:
                self.container.remove_item(self.container.upvotes)
                
            self.container.add_item(self.container.upvotes)
            
            # Remove footer first if exists
            if self.container.footer in self.container.children:
                self.container.remove_item(self.container.footer)

            # Add footer back at the end
            self.container.add_item(self.container.footer)
            
            # Logic for footer fallback
            if post.get("subreddit"):
                self.container.footer.content = f"**Page {self.page+1}/{len(self.posts)}** - From `r/{post.get('subreddit', None)}`"

            
            def truncate(text: str, limit: int):
                if len(text) <= limit:
                    return text
                return text[: limit - 3].rstrip() + "..."
            
            MAX_DESC = 3700
            
            reddit_upvotes = post.get("ups", 0)
            
            self.container.upvotes.content = f"### {Emojis.UPVOTE} `{reddit_upvotes}`"
                
            if post.get("text"):
                self.container.description.content = truncate(post["text"], MAX_DESC)
            elif post.get("error"):
                self.container.description.content = truncate(post["error"], MAX_DESC)
            else:
                self.container.remove_item(self.container.description)
                self.container.remove_item(self.container.sep1)

            print("Successfully rendered!")
            return self.container
        except Exception as e:
            print(e)
            traceback.print_exc()


    async def first_cb(self, inter: discord.Interaction):

        self.page = 0
        await self.render_embed(self.posts[self.page])
        self.refresh_buttons()
        
        await inter.response.edit_message(view=self)
        
    async def prev_cb(self, inter: discord.Interaction):

        if self.page > 0:
            self.page -= 1
            await self.render_embed(self.posts[self.page])
            self.refresh_buttons()
            
            await inter.response.edit_message(view=self)

    async def next_cb(self, inter: discord.Interaction):
        try:
            if self.page < len(self.posts) - 1:
                self.page += 1
                await self.render_embed(self.posts[self.page])
                self.refresh_buttons()
                
                await inter.response.edit_message(view=self)
        except Exception as e:
            print(e)

    async def last_cb(self, inter: discord.Interaction):

        self.page = len(self.posts) - 1
        await self.render_embed(self.posts[self.page])
        self.refresh_buttons()
        
        await inter.response.edit_message(view=self)
            
    def refresh_buttons(self):
        total_pages = len(self.posts)
        for item in self.controls.children:
            if item.label == "<<":
                item.disabled = self.page == 0
            elif item.label == "<":
                item.disabled = self.page == 0
            elif item.label == ">":
                item.disabled = self.page >= total_pages - 1
            elif item.label == ">>":
                item.disabled = self.page >= total_pages - 1