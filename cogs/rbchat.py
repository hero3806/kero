import base64
import aiohttp
import discord
from discord.ext import commands
from imports import apiserver

class RBchat(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.webhook_url = "https://discord.com/api/webhooks/1386327526699302982/cb1oLBs0in0XmpC-Y2EzXpX67e1UXG5x4sTzKBKyML-3Qb1XNint4WkZuKpV4vRXKuuH"
        
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        if message.channel.id != 1385653150698045650: return
        for ws in apiserver.clients:
            try:
                avatar_bytes = await message.author.avatar.read() if message.author.avatar else None
                avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
                await ws.send_json({
                    "author": message.author.display_name,
                    "author_pic": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None,
                    "content": message.content,
                    "created_at": message.created_at.isoformat()
                })
            except Exception as e:
                print("ERROR", e)
                pass

    async def send_to_discord(self, message: str):
        async with aiohttp.ClientSession() as session:
            if "@everyone" in message or "@here" in message:
                message = message.replace("@everyone", "`@everyone`").replace("@here", "`@here`")
                
            webhook_payload = {
                "content": message,
                "username": "Foxy :3",
            }
            async with session.post(self.webhook_url, json=webhook_payload) as resp:
                print(f"Webhook sent with status {resp.status}")
            
async def setup(client):
    await client.add_cog(RBchat(client))