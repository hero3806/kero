import asyncpraw
import discord
import os

from .container import Container

class Posts:
    
    def __init__(self, subreddit: str):
        self.subreddit = self._parse_subreddit(subreddit)
        self.RedditAPI = asyncpraw.Reddit(
            client_id= os.getenv("CLIENT_ID"),
            client_secret= os.getenv("CLIENT_SECRET"),
            user_agent= "redditFM Discord Bot by u/WhoTheHeckIsHero"
        )
        
        self.container = Container()

        # Create ActionRow
        self.controls = discord.ActionRow()

        # Create buttons
        self.first_btn = discord.ui.Button(label="<<", style=discord.ButtonStyle.blurple, disabled=True)
        self.prev_btn  = discord.ui.Button(label="<",  style=discord.ButtonStyle.blurple, disabled=True)
        self.next_btn  = discord.ui.Button(label=">",  style=discord.ButtonStyle.blurple)
        self.last_btn  = discord.ui.Button(label=">>", style=discord.ButtonStyle.blurple)

        self.first_btn.callback = self.first_cb
        self.prev_btn.callback = self.prev_cb
        self.next_btn.callback = self.next_cb
        self.last_btn.callback = self.last_cb
        self.upvote_btn.callback = self.upvote_cb
        
        # Add buttons to ActionRow
        self.controls.add_item(self.first_btn)
        self.controls.add_item(self.prev_btn)
        self.controls.add_item(self.next_btn)
        self.controls.add_item(self.last_btn)

        self.add_item(self.container)  # layout
        self.add_item(self.controls)   # buttons directly in the view

        
        
    def _parse_subreddit(self, subreddit: str):
        return subreddit.removeprefix("r/")
    
    def get_posts(self, amount: int = 10):
        # TODO
        return
    
    def get_post(self):
        # TODO
        return

    def render_embed(self, posts: dict):
        # TODO
        return
    
    
