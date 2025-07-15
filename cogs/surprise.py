import asyncio
import datetime
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands
from discord.ext import tasks
import discord.opus

class Suprises(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.client._surprise_triggered = False
        self.client._pre_surprise_triggered = False
        self.voice_client: discord.VoiceClient = None
        try:
            discord.opus.load_opus('/opt/homebrew/lib/libopus.dylib')
        except:
            pass
        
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
        coro = self.play_loop(self.voice_client, "resources/audios/buymepresents.mp3")
        self.client.loop.create_task(coro)
                
    @tasks.loop(minutes=1)
    async def check_midnight(self):
        now = datetime.datetime.now(ZoneInfo("Europe/London"))
        
        # triggers an hour before midnight
        self.waiting_room: discord.VoiceChannel = None
        self.category: discord.CategoryChannel = None
        self.bday_party_vc: discord.VoiceChannel = None
        
        if (now.day == 15 and now.month == 7 and 
            now.hour == 16 and now.minute == 30 and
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
                f"Let's wish Watcher a happy birthday!!! :D\nDefinitely not a reschedule..."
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
            now.hour == 17 and now.minute == 30 and 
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

            if self.voice_client:
                if self.voice_client.is_connected():
                    self.voice_client.stop()
                else:
                    self.voice_client = await self.bday_party_vc.connect()

            if self.bday_party_vc and self.waiting_room:
                for member in self.waiting_room.members:
                    await member.move_to(self.bday_party_vc)
                    
                await self.waiting_room.delete()
                
                self.bday_party_vc.edit(overwrites={
                    guild.default_role: discord.PermissionOverwrite(connect=True, speak=True)
                })
                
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
                "## From awstaples:\n"
                "Happy birthday Sev! It’s just a day to chill, and enjoy yourself, maybe spend time with family. I can still remember rb smp s1, "
                "when we pretty much first met each other properly, you was one of the chillest on that server , and if your the centre of most of us here, "
                "I’m sure you’re even better irl. We had a little beef and I honestly apologise so much for that , but it’s a thing for the past , GCSE’s are out the way, "
                "you can just focus on life. Hope you have a great day, and don’t drink too much 🤣\n\n"
                "## From Rooh:"
                "Happy Birthday Watcher. After tough work of non-stop revision for GCSEs. You can now fully relax and enjoy every moment of this special day. "
                "Now that you are kinda old enough - according to the Uk- you can learn to drive, how exciting yung nigga. "
                "Hope this year brings lots of good memories (maybe Boris gets a gf or hero becomes thin). Enjoy yung one!\n\n"
                "## From Rex/Kloudy"
                "Happy birthday watcher!!\n"
                "I know we don’t talk much  and never really properly knew each other but uh yeah!!!!!! I have some birthday songs for u <3\n"
                "“Happy birthday to u\n"
                "Ur one hundred and two\n"
                "U smell like a monkey\n"
                "And you look like one two”\n"
                "“One two three, one two three, one two three four, this is the new song we sing for birthdays. Bouncy and merry and not very scary, the new birthday song”\n"
                "Love u daddy watcher\n\n"
                "-# VIVA LA RB!!"
            )
            
            guild = self.client.get_guild(1290743571023925279)
            channel = guild.get_channel(1290791017590689934)
            
            await channel.send(announcement)
        
        if now.day == 17 and now.month == 7:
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