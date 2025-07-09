from imports.jsonloaders import DBManager
import asyncio
import discord
from discord.ext import commands
from discord.ext import tasks
import aiohttp

class Notifs(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        self.tracked_ig_accounts = {
            "sabrinacarpenter": {},
            "theweeknd": {}
        }
        self.client.loop.create_task(self.load_last_post_ids())
        self.check_instagram.start()

    async def load_last_post_ids(self):
        db = DBManager()
        await db.connect()
        cached = await db.get_json("instagram_tracker") or {}
        await db.close()
        for username in self.tracked_ig_accounts:
            self.tracked_ig_accounts[username]["last_post"] = cached.get(username)


    async def get_latest_instagram_post(self, username):
        url = f"https://api.apify.com/v2/actor-tasks/instagram-post-scraper~{username}/run-sync-get-dataset-items?token=apify_api_lx3O7jGdMVH4WQAbI6zlKTJBGqwdnD0vSPCs"
        
        payload = {
            "searchType": "user",
            "search": username,
            "resultsType": "posts",
            "resultsLimit": 1
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    for post in data:
                        if not post.get("isPinned", False):
                            return {
                                "id": post.get("shortCode"),
                                "url": f"https://www.instagram.com/p/{post.get('shortCode')}/"
                            }
                else:
                    print(f"❌ API request failed for {username}: {response.status}")
        return None
    
    @tasks.loop(minutes=30)
    async def check_instagram(self):
        try:
            for username, info in self.tracked_ig_accounts.items():
                latest_post = await self.get_latest_instagram_post(username)
                if latest_post and (info["last_post"] is None or latest_post["id"] != info["last_post"]):
                    info["last_post"] = latest_post["id"]
                    channel = self.client.get_channel(1392433300949438625)
                    if channel:
                        await channel.send(f"📸 New post by **{username}**!\n{latest_post['url']}")
            db = DBManager()
            await db.connect()
            await db.set_json("instagram_tracker", {u: d.get("last_post") for u, d in self.tracked_ig_accounts.items()})
            await db.close()
        except Exception as e:
            print(e)
                    
async def setup(bot: commands.Bot):
    await bot.add_cog(Notifs(bot))