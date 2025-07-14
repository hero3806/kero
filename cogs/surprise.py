import asyncio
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
        self.voice_client: discord.VoiceClient = None
        self.check_midnight.start()

    def cog_unload(self):
        self.check_midnight.cancel()
        
    async def play_loop(self, voice_client: discord.VoiceClient, source_url: str):
        while voice_client.is_connected():
            voice_client.play(
                discord.FFmpegPCMAudio(source_url, options="-vn"),
                after=lambda e: print(f"Song finished with error: {e}") if e else None
            )
            
            while voice_client.is_playing() or voice_client.is_paused():
                await asyncio.sleep(1)
                
    def after_song(self):
        coro = self.play_loop(self.voice_client, "resources/buymepresents.mp3")
        self.client.loop.create_task(coro)
                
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
                    guild.default_role: discord.PermissionOverwrite(connect=False, speak=True, view_channel=True)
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
            
            # Connect bot to the birthday VC
            self.voice_client = await self.bday_party_vc.connect()

            # Play a song in loop
            self.client.loop.create_task(
                self.play_loop(self.voice_client, "resources/audios/KRB.mp3")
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

            if self.voice_client and self.voice_client.is_connected():
                self.voice_client.stop()
                await self.voice_client.disconnect(force=True)

            if self.bday_party_vc and self.waiting_room:
                for member in self.waiting_room.members:
                    await member.move_to(self.bday_party_vc)
                    
                await self.waiting_room.delete()
                
                self.bday_party_vc.edit(overwrites={
                    guild.default_role: discord.PermissionOverwrite(connect=True, speak=True)
                })
                
                if not self.voice_client or not self.voice_client.is_connected():
                    self.voice_client = await self.bday_party_vc.connect()
                
                self.voice_client.play(
                    discord.FFmpegPCMAudio("resources/audios/hbdwatcher.mp3", options="-vn"),
                    after=lambda e: self.after_song()
                )

                
            announcement = (
                "|| <@1291285050054410250> ||\n"
                "# HAPPY BIRTHDAY <@1072157363345297448>!! 🥳\n\n"
                "## From Hero:\n"
                "We may have had our differences but one thing is for sure that you will be the greatest owner"
                "of RB and the ONLY owner of RB that is actually good (aws fck u), you've created something special for everyone and that's impressive in on itself. "
                "You will always be remembered as someone who started something special for everyone.\n\n"
                "We love you :heart:\n\n"
                "## From Ant:\n"
                "HAPPY BIRDAY WATCHER,honestly even though we have had some beef i still consider you as a good friend,"
                "we have had our fair disagreements but i dont consider you a bad owner honestly continuing this server for a year is impressive" 
                "and you are a big part too i hope you live a very happy life and  good luck on what comes next in your life\n\n"
                "## From Boris:\n"
                "happy birthday watcher. im so happy on what youve built here. this entire place, rb as a whole. its great."
                "its had its ups and downs, but i damn sure wouldnt have spent my last year with anyone but you guys. "
                " even with the sad bits and arguments and whatnot, i wouldnt trade it for anything. "
                " especially withj you guys being my pretty much only friends. thanks. for everything. from the bottom of my heart, happy birthday ya nonce\n\n"
                "“Age is just a number. It's totally irrelevant unless, of course, you happen to be a bottle of wine.” — Joan Collins\n\n"
                "-# VIVA LA RB!!"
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