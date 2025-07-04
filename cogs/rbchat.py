import base64
import aiohttp
import discord
from discord.ext import commands
from imports import apiserver
from imports.apiserver import fastapi_loop
import asyncio

class RBchat(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.author.bot: return
        for ws in apiserver.clients:
            try:
                reply_data = None
                
                if message.reference and isinstance(message.reference.resolved, discord.Message):
                    original = message.reference.resolved
                    avatar_bytes = await original.author.avatar.read() if original.author.avatar else None
                    avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
                    reply_data = {
                        "author": original.author.display_name,
                        "content": original.content[:100],  # Truncate if needed
                        "avatar": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None, 
                    }
                    
                avatar_bytes = await message.author.avatar.read() if message.author.avatar else None
                avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
                
                attachments = [a.url for a in message.attachments]

                asyncio.run_coroutine_threadsafe(ws.send_json({
                    "channel_id": str(message.channel.id),
                    "author": message.author.display_name,
                    "author_pic": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None,
                    "content": message.content,
                    "created_at": message.created_at.isoformat(),
                    "attachments": attachments,
                    "reply_to": reply_data
                }), fastapi_loop)
            except Exception as e:
                print("ERROR", e)
                pass

    async def send_to_discord(self, message: str, channel_id: str):
        if "@everyone" in message or "@here" in message:
            message = message.replace("@everyone", "`@everyone`").replace("@here", "`@here`")
            
        channel = self.client.get_channel(int(channel_id))
        print(f"[DEBUG] Bot ready: {self.client.is_ready()}")
        print(f"[DEBUG] Channel lookup result: {channel}")

        if channel is None:
            print(f"Channel with ID {channel_id} not found.")
            return

        if not isinstance(channel, discord.TextChannel):
            print(f"[ERROR] Channel {channel_id} is not a TextChannel.")
            return

        try:
            webhooks = await channel.webhooks()
        except Exception as e:
            print(f"Failed to fetch webhooks for channel {channel.id}: {e}")
            return

        webhook = discord.utils.get(webhooks, name="Foxy :3")
        
        if webhook is None:

            with open("resources/images/foxy.png", "rb") as f:
                avatar = f.read()

            webhook = await channel.create_webhook(name="Foxy :3", avatar=avatar)
            print(f"Created new webhook in #{channel.name} with avatar")
        
        await webhook.send(content=message, username="Foxy :3")
        
    async def get_messages(self, channel: discord.TextChannel = "1385653150698045650"):

        
        messages = []
        async for message in channel.history(limit=40):
            reply_data = None
                
            if message.reference and isinstance(message.reference.resolved, discord.Message):
                original = message.reference.resolved
                avatar_bytes = await original.author.avatar.read() if original.author.avatar else None
                avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
                reply_data = {
                    "author": original.author.display_name,
                    "content": original.content[:100],
                    "avatar": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None, 
                }
                
            avatar_bytes = await message.author.avatar.read() if message.author.avatar else None
            avatar_base64 = base64.b64encode(avatar_bytes).decode("utf-8") if avatar_bytes else None
            
            attachments = [a.url for a in message.attachments]
            messages.append({
                "author": str(message.author.display_name),
                "author_pic": f"data:image/png;base64,{avatar_base64}" if avatar_base64 else None,
                "content": message.content,
                "created_at": message.created_at.isoformat(),
                "attachments": attachments,
                "reply_to": reply_data
            })
        return messages
            
async def setup(client):
    await client.add_cog(RBchat(client))