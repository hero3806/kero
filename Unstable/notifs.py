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
        print("gets last ids")

    async def get_latest_instagram_post(self, username):
        print("gets")
    
    @tasks.loop(minutes=30)
    async def check_instagram(self):
        try:
            print("checks")
        except Exception as e:
            print(e)
                    
async def setup(bot: commands.Bot):
    await bot.add_cog(Notifs(bot))