import discord
from discord.ext import commands
from discord.ext import tasks
import aiohttp

class Notifs(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        self.tracked_ig_accounts = {
            "sabrinacarpenter": None,  # Will store last known post ID
            "jake557788100": None
        }
        self.check_instagram.start()
        
    
    async def get_latest_instagram_post(self, username):
        try:
            url = f"https://www.instagram.com/{username}/?__a=1&__d=dis"
            headers = {
                "User-Agent": "Mozilla/5.0"
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        try:
                            node = data["graphql"]["user"]["edge_owner_to_timeline_media"]["edges"][0]["node"]
                            return {
                                "id": node["id"],
                                "url": f"https://www.instagram.com/p/{node['shortcode']}/"
                            }
                        except Exception:
                            return None
                    else:
                        return None
                    
        except Exception as e:
            print(e)
    
    @tasks.loop(seconds=5)
    async def check_instagram(self):
        try:
            for username in self.tracked_ig_accounts:
                latest_post = await self.get_latest_instagram_post(username)
                if latest_post and latest_post["id"] != self.tracked_ig_accounts[username]:
                    # Update last known post
                    self.tracked_ig_accounts[username] = latest_post["id"]
                    
                    print(self.tracked_ig_accounts[username])
                    # Send notification
                    channel = self.client.get_channel(1392433300949438625)
                    if channel:
                        await channel.send(
                            f"📸 New post by **{username}**!\n{latest_post['url']}"
                        )
        except Exception as e:
            print(e)
                    
async def setup(bot: commands.Bot):
    await bot.add_cog(Notifs(bot))