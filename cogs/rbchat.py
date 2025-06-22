import aiohttp
import discord
from discord.ext import commands
from imports import apiserver

class RBchat(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.webhook_url = "https://discord.com/api/webhooks/1385929340038156308/l5pD3FABA3CswvgWwOam4XHtrwZ9PCS5S8ti5JiLoDTrBjMJbH1VO0zXN2ojmPknrMcv"
        
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        if message.channel.id != 1385653150698045650: return
        for ws in apiserver.clients:
            try:
                await ws.send_json({
                    "author": message.author.name,
                    "message": message.content
                })
            except Exception as e:
                print("ERROR", e)
                pass

    async def send_to_discord(self, message: str):
        async with aiohttp.ClientSession() as session:
            webhook_payload = {
                "content": message,
                "username": "Foxy :3",
            }
            async with session.post(self.webhook_url, json=webhook_payload) as resp:
                print(f"Webhook sent with status {resp.status}")
            
async def setup(client):
    await client.add_cog(RBchat(client))