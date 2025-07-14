import datetime
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands
from discord.ext import tasks

class Suprises(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.client._surprise_triggered = False
        self.client._pre_surprise_triggered = False
        self.check_midnight.start()

    def cog_unload(self):
        self.check_midnight.cancel()
        
    @tasks.loop(minutes=1)
    async def check_midnight(self):
        now = datetime.datetime.now(ZoneInfo("Europe/London"))
        
        # triggers an hour before midnight
        self.waiting_room: discord.VoiceChannel = None
        self.category: discord.CategoryChannel = None
        self.bday_party_vc: discord.VoiceChannel = None
        
        if (now.day == 14 and now.month == 7 and 
            now.hour == 23 and now.minute == 0 and 
            not getattr(self.client, "_pre_surprise_triggered", False)):

            # dont repeat pls
            self.client._pre_surprise_triggered = True
            
            # Code triggering
            print("[KERO] One hour until midnight on 15th July UK time")
            
            # -----------------------------------------------------------
            
            guild = self.client.get_guild(1290743571023925279)
            
            # Create BDAY category
            self.category = await guild.create_category(
                name="Birthday Party",
                position=4
            )
            
            # Creates Waiting Room
            self.waiting_room = await self.category.create_voice_channel(
                name="😚┃Waiting Room",
                overwrites={
                    guild.default_role: discord.PermissionOverwrite(connect=True, speak=False)
                }
            )
            
            # Create main BDAY PARTY channel
            self.bday_party_vc = await self.category.create_voice_channel(
                name="🥳┃BIRTHDAY PARTY",
                overwrites={
                    guild.default_role: discord.PermissionOverwrite(connect=False, speak=True, view_channel=False)
                }
            )
            
            # Wishes Channel
            await self.category.create_text_channel(
                name="✨┃wishes"
            )
            
            announcement = (
                f"|| <@1291285050054410250> ||\n"
                f"# WATCHER'S BIRTHDAY IN AN HOUR, PLEASE JOIN <#{self.waiting_room.id}>\n\n"
                f"Let's wish Watcher a happy birthday!!! :D"
            )
            
            channel = guild.get_channel(1290791017590689934)
            
            await channel.send(announcement)

        # check for exactly 15th July, 00:00 britisih time
        if (now.day == 15 and now.month == 7 and 
            now.hour == 0 and now.minute == 0 and 
            not self.client._surprise_triggered):
            
            # dont repeat pls
            self.client._surprise_triggered = True

            # Code triggering
            print("[KERO] It's midnight on 15th July UK time")
            
            # -----------------------------------------------------------
            

            if self.category:
                for channel in self.category.voice_channels:
                    if channel.name == "😚┃Waiting Room":
                        self.waiting_room = channel
                    elif channel.name == "🥳┃BIRTHDAY PARTY":
                        self.bday_party_vc = channel

            if self.bday_party_vc and self.waiting_room:
                for member in self.waiting_room.members:
                    await member.move_to(self.bday_party_vc)
                    
                await self.waiting_room.delete()
                
            announcement = (
                "|| <@1291285050054410250> ||\n"
                "# HAPPY BIRTHDAY <@1072157363345297448>!! 🥳\n\n"
                "## From Hero:\n"
                "We may have had our differences but one thing is for sure that you will be the greatest owner"
                "of RB and the ONLY owner of RB that is actually good (aws fck u). "
                "You will always be remembered as someone who started something special for everyone.\n\n"
                "We love you :heart:"
            )
            
            guild = self.client.get_guild(1290743571023925279)
            channel = guild.get_channel(1290791017590689934)
            
            await channel.send(announcement)
        
        if now.day == 16 and now.month == 7:
            self.client._surprise_triggered = False
            self.client._pre_surprise_triggered = False
            
            if not self.category:
                guild = self.client.get_guild(1290743571023925279)
                for category in guild.categories:
                    if category.name == "Birthday Party":
                        await category.delete()
                        return
            
            try:
                await self.category.delete()
            except discord.NotFound:
                pass
            
                    
    @check_midnight.before_loop
    async def before_check(self):
        await self.client.wait_until_ready()

async def setup(bot: commands.Bot):
    await bot.add_cog(Suprises(bot))