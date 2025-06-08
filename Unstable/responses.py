import asyncio
import random
import discord
from discord.ext import commands
from discord.ext import tasks

class Responses(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.message_task.start()
        
    @tasks.loop(count=1)
    async def message_task(self):
        await self.client.wait_until_ready()
        channel = self.client.get_channel(1359868654564544668)
        
        while not self.client.is_closed():
            wait = random.randint(600, 720)
            await asyncio.sleep(wait)
            
            sent_message = await channel.send("yo guys")
            
            keywords = [
                "waht", "what", "wgat",
                "ehat", "wjat", "whst"
            ]
            
            def check(msg: discord.Message):
                return (
                    msg.reference is not None and
                    isinstance(msg.reference.resolved, discord.Message) and
                    msg.reference.resolved.id == sent_message.id and
                    msg.channel.id == channel.id and
                    any(keyword in msg.content.lower() for keyword in keywords)
                )
                
            try:
                replies = [
                    "i shidded", "skibidi", "ur ugly",
                    "i forgor", "idk", "im gay", "https://cdn.discordapp.com/attachments/1359868654564544668/1380841296155115530/image.gif",
                    "https://cdn.discordapp.com/attachments/1359868654564544668/1380803163933904987/heist.gif"
                ]
                
                reply = await self.client.wait_for("message", check=check, timeout=120)
                async with channel.typing():
                    await asyncio.sleep(3)
                await reply.reply(random.choice(replies))
                
            except asyncio.TimeoutError:
                pass
            
            
            
async def setup(bot: commands.Bot):
    await bot.add_cog(Responses(bot))