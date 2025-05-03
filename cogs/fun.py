import asyncio
from collections import defaultdict, deque
import datetime
import json
import os
import random
import re
import traceback
import discord
from discord.ext import commands
from discord.ext import tasks
import praw
import requests

wchannel = None

class Fun(commands.Cog):
    """Some Goofy commands that do ABSOLUTELY NOTHING!"""
    def __init__(self, client: commands.Bot):
        self.client = client
        self.msgdel = deque(maxlen=4)
        self.msgreacted = deque(maxlen=5)
        self.edited_messages = defaultdict(list)
        self.redditAPI = praw.Reddit(
            client_id="I3ffB1_Ptra_a1xNms6Iug",
            client_secret="62zJFUaYCJObRgkku1Ovp-Tt2OgOaw",
            user_agent="keroREAL"
        )
        self.messages = defaultdict(list)
        self.afkpings = defaultdict(list)
        
    def load_json(self, file):
        os.makedirs(os.path.dirname(file), exist_ok=True)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    counts = json.load(f)
            else:
                counts = {}
        except json.JSONDecodeError:
            counts = {}
            
        return counts
    
    def get_meme(self, subreddit:str):
        url = f"https://meme-api.com/gimme/{subreddit}"
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code != 200:
                return "Meme Not Found", None, f"Error fetching meme: HTTP {response.status_code}"

            try:
                data = response.json()
            except ValueError:
                return "Meme Not Found", None, "Error fetching meme: Invalid JSON returned"

            # Check for API-specific error messages
            if "message" in data:
                return "Meme Not Found", None, "Error fetching meme: " + data["message"]

            # Continue as normal
            title = data.get("title", "Unknown Meme")
            image_url = data.get("url")
            description = data.get("selftext", "")

            return title, image_url, description

        except Exception as e:
            print(f"Error fetching meme: {e}")
            return "Meme Not Found", None, "Error fetching meme"
        
        
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        """
        if message.author.id == 1006117381648695296:
            sentences = [
                "<@1006117381648695296> fuck you neon, all my homies hate neon.",
                "<@1006117381648695296> you probably like kids like boris don't you",
                "<@1006117381648695296> your afk feature is TERRIBLE, just use Kero's `$afk <reason/optional>` featuer fr",
                "<@1006117381648695296> how can a bot be so bad like WHAT??? (still better than RB bot tho)",
                "<@1006117381648695296> ,fm my ass"
            ]
            
            chosen = random.choice(sentences)
                                                                                                    # enable when boris annoying x2
            await message.channel.send(chosen)
            
        if message.author.id == 1351223352236445738:
            sentences = [
                "<@1351223352236445738> you're such an ass bot, doesn't even have a built-in \\help command",
                "<@1351223352236445738> bro's owner fell for the same prank 20 times :skull:",
                "<@1351223352236445738> imagine now knowing JSON, couldn't be me",
                "<@1351223352236445738> just put the fries in the bag at this point",
                "<@1351223352236445738> this is just embarrasing :sob: "
            ]
            
            chosen = random.choice(sentences)
            
            await message.reply(chosen)
        """
        if message.author.bot: return
        
            
        if message.author.id in self.afkpings:
            embed = discord.Embed(
                title=f"<:star:1352674534733385749> Welcome Back, {message.author.display_name}!",
                description=f"Reason: `{self.afkpings[message.author.id]["reason"]}`",
                color=discord.Color.green()
            )

            # Add a field showing the users who pinged them and their messages
            if message.author.id in self.messages:
                field_description = ""
                for pinged_user_id, pinged_messages in self.messages[message.author.id].items():
                    pinged_user = message.guild.get_member(pinged_user_id)
                    if pinged_user:
                        # Combine all messages from the same user
                        for msg in pinged_messages:
                            mention = f"<@{message.author.id}>"
                            
                            # Remove any Mentions
                            content = msg["content"].replace(mention, "").strip()
                            
                            # Regex removal of https links.
                            content = re.sub(r'https?://\S+', '', content).strip()
                            
                            # If message empty, fallback to "jump to message"
                            content = content if content else "Jump to message"
                            
                            field_description += f"`{pinged_user.display_name}:` {mention} -> [{content}]({msg["link"]})\n"

                embed.add_field(
                    name="Users who pinged you:",
                    value=field_description if field_description else "No one has pinged you!",
                    inline=False
                )

            # Remove the user from the AFK list and clear their messages
            del self.afkpings[message.author.id]
            if message.author.id in self.messages:
                del self.messages[message.author.id]

            # Send the "Welcome Back" embed
            await message.channel.send(embed=embed)
            
        if self.afkpings and message.mentions:
            for mentioned_user in message.mentions:
                if mentioned_user.id in self.afkpings:
                    # Initialize the messages dictionary for the mentioned user if not present
                    if mentioned_user.id not in self.messages:
                        self.messages[mentioned_user.id] = {}

                    # Store the message content and the user who pinged
                    if message.author.id not in self.messages[mentioned_user.id]:
                        self.messages[mentioned_user.id][message.author.id] = []
                    self.messages[mentioned_user.id][message.author.id].append({
                        "content": message.content,
                        "link": message.jump_url
                    })

                    # Notify that the mentioned user is AFK
                    await message.channel.send(embed=discord.Embed(
                        title="<:warning:1352674332928774144> This user is AFK!",
                        description=f"{mentioned_user.display_name} is AFK because: `{self.afkpings[mentioned_user.id]["reason"]}`",
                        color=discord.Color.yellow()
                    ))
                    

        
    @commands.Cog.listener()
    async def on_message_delete(self, message:discord.Message):
        if message.author.bot: return
        if message.content.startswith("$"): return
        embed = discord.Embed(
            description=message.content,
            color=discord.Color.green()
        )
            
        embed.set_author(
            name=message.author.name,
            icon_url=message.author.avatar.url
        )
        
        embed.timestamp = message.created_at
        
        await message.channel.send(embed=embed)
        
        self.msgdel.append(message)

    @commands.Cog.listener()
    async def on_message_edit(self, before:discord.Message, after:discord.Message):
        if before.author.bot or before.content == after.content: return
        self.edited_messages[before.id].append(before.content)
        
    @commands.Cog.listener()
    async def on_reaction_remove(self, reaction: discord.Reaction, user: discord.User):
        if user.bot: return
        self.msgreacted.append({
            "reaction": reaction,
            "user": user,
            "timestamp": datetime.datetime.now(datetime.timezone.utc),
            "url": reaction.message.jump_url
        })
        
    """
    @tasks.loop(seconds=5)
    async def cooked(self):
        RBBOT_ID = 1351223352236445738
        RISHYS_BASEMENT = 1290743571023925279
        
        BOT_ROLE_ID = 1291249673981399102
        SERVER_BOT_ROLE_ID = 1352731790321782966
        
        guild = self.client.get_guild(RISHYS_BASEMENT)
        user = guild.get_member(RBBOT_ID)
        
        try:
            user.roles.remove(BOT_ROLE_ID)
            user.roles.remove(SERVER_BOT_ROLE_ID)
        except Exception as e:
            print(e)
            
    """
    @commands.is_owner()
    @commands.command()
    async def run(self, ctx:commands.Context,*,command:str):
        """Definitely didn't steal this from Albert"""
        try:
            local_scope = {
                "ctx": ctx,
                "bot": self.client,
                "discord": discord,
                "commands": commands,
                "self": self,
            }
            
            exec(
                f"async def __exec():\n"
                + "\n".join(f"    {line}" for line in command.splitlines()),
                local_scope,
            )
            
            result = await local_scope["__exec"]()
            if result:
                await ctx.send(f"Output: `{result}`")
        except Exception as e:
            error_text = "".join(traceback.format_exception(type(e), e, e.__traceback__))
            error_text = re.sub(r"shivanshverma", "skibidi", error_text, flags=re.IGNORECASE)
            print(e)
            if len(error_text) > 1990:
                error_text = error_text[:1990] + "..."
            await ctx.send(f"An error occurred:\n```py\n{error_text}```")   
        
    @commands.command()
    async def bestbot(self,ctx:commands.Context):
        """Kero's the best bot"""
        await ctx.send("Who has better aura?: KERO \n Who can looks max?: KERO \n Who can't do a command?: BORIS 2.0 \n Who uses python?: KERO \n **OVERALL AURA: KERO (ate and left no crumbs)**")
        
    @commands.command()
    async def displayname_test(self,ctx:commands.Context):
        await ctx.send(ctx.author.display_name)
        

    @commands.is_owner()
    @commands.command()
    async def about(self,ctx:commands.Context):
        await ctx.send("my mother is kloudy and my father is hero (my name is \"Kero\" for a reason ffs)")

    @commands.command()
    async def hardcoreCorn(self, ctx):
        """Sends some hardcore corn (iykyk)"""
        img = "https://cdn.openart.ai/stable_diffusion/a702a995268af11ffafbd0477116123f88e98c04_2000x2000.webp"
        embed=discord.Embed(
            title="**get your mind outta the gutter**",
            color=discord.Colour.dark_red()
        )
        
        embed.set_image(url=img)
        await ctx.send(embed=embed)

    @commands.command()
    async def bigBanana(self, ctx):
        """Sends some big \"bananas\" (iykyk)"""
        img = "https://i.imgur.com/XNUqTjj.jpeg"
        embed=discord.Embed(
            title="you ain't gettin shit",
            color=discord.Colour.dark_red()
        )
        
        embed.set_image(url=img)
        await ctx.send(embed=embed)
        
    @commands.command()
    async def bestmcplayer(self, ctx:commands.Context):
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
        await ctx.send("HEROS THE BEST BEDWARS PLAYER AND HYPIXEL PLAYER EVER")
    @commands.command()
    async def userPfp(self, ctx, member: discord.Member):
        """Grabs someone's profile picture in the server."""
        pfpEmbed = discord.Embed(
            title=":white_check_mark: Profile Photo of " + str(member),
            color=discord.Colour.green()
        )
        pfpEmbed.set_image(url=member.avatar)
        await ctx.send(embed=pfpEmbed)
        
    @commands.command()
    async def serverPfp(self, ctx:commands.Context):
        """Grabs the current server's profile picture"""
        pfpEmbed = discord.Embed(
            title=":white_check_mark: Guild Photo",
            color=discord.Colour.green()
        )
        await ctx.message.delete()
        pfpEmbed.set_image(url=ctx.guild.icon)
        await ctx.send(embed=pfpEmbed)
        
    @commands.command()
    async def dyk(self, ctx:commands.Context):
        """Use this command when someone doesn\'t know \"muting a channel\" means."""
        try:
            embed=discord.Embed(
                title="**Did you know that you can mute a channel! CRAZY RIGHT???**",
                color=discord.Colour.blurple()
            )
            embed.set_image(url="https://i.imgur.com/SOmvEja.png")  
            await ctx.send(embed=embed)
        except Exception as e:
            print(e)

    @commands.command()
    async def snipe(self, ctx:commands.Context):
        """Snipe someone's ass."""
        if not self.msgdel:
            await ctx.send(embed=discord.Embed(
                description=":x: No deleted messages!",
                color=discord.Color.red()
            ))
            return
        embeds = []
        for message in self.msgdel:
            guild = message.guild
            
            edited_before = self.edited_messages.get(message.id, [])
            edited_before.append(message.content)  
            
            embed = discord.Embed(
                description=message.content,
                color=discord.Color.green()
            )
            
            if edited_before:
                history = "\n".join([f"Edit #{i+1}: {content}" for i, content in enumerate(edited_before)])
                embed.add_field(name="Edit History:", value=history, inline=False)

            if message.attachments:
                for attachment in message.attachments:
                    if attachment.url.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                        embed.set_image(url=attachment.url)
                    else:
                        # Add non-image attachments as clickable links
                        embed.add_field(
                            name="Attachment",
                            value=f"[{attachment.filename}]({attachment.url})",
                            inline=False
                        )
                        
            embed.set_author(
                name=message.author.name,
                icon_url=message.author.avatar.url
            )
            embed.timestamp = message.created_at
            embeds.append(embed)
        if len(embeds) >=10:
            for embed in embeds:
                await ctx.send(embed=embed)
        else:
            await ctx.send(embeds=embeds)
            
    @commands.command()
    async def reactionsnipe(self, ctx:commands.Context):
        try:
            if not self.msgreacted:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> No Messages Reacted!"
                ))
                return
            
            embeds = []
            for reaction_obj in self.msgreacted:
                reaction = reaction_obj["reaction"]
                user = reaction_obj["user"]
                timestamp = reaction_obj["timestamp"]
                url = reaction_obj["url"]
                
                embed = discord.Embed(
                    description=f"`Reaction:` {reaction.emoji}\n `Message:` {url}",
                    color=discord.Color.green()
                )
                
                embed.timestamp = timestamp
                embed.set_author(
                    name=user.display_name,
                    icon_url=user.avatar.url
                )
                
                embeds.append(embed)
                
            await ctx.send(embeds=embeds)
        except Exception as e:
            print("Error in reactionsnipe command:", e)
        
        
    @commands.command()
    async def ooc(self, ctx):
        """Picks a random message out of context."""
        now = datetime.datetime.now(datetime.UTC)

        msgs = []

        async for message in ctx.channel.history(limit=100):
            if (now - message.created_at).total_seconds() <= 600:
                if message.author.bot: continue
                msgs.append(message)

        if msgs:
            random_msg = random.choice(msgs)
            await ctx.send(f"`Here's the OUT OF CONTEXT message: ` {random_msg.jump_url}")
        else:
            await ctx.end("NO MESSAGES")
            
    @commands.command()
    async def say(self, ctx:commands.Context,*, msg):
        """(personal favourite) make the bot say something"""
        await ctx.message.delete()
        if "@everyone" in msg:
            await ctx.send(f"{ctx.author.mention} is a sore loser and i hate this man")
            return
        await ctx.send(msg)
        
    @commands.command()
    async def afk(self, ctx:commands.Context,*, reason:str = "AFK"):
        """Make the bot say something and then delete it"""
        await ctx.message.delete()
        await ctx.send(embed=discord.Embed(
            title="<:tick:1352674451099095180> AFK set!",
            description=f"AFK for: `{reason}`",    
            color=discord.Colour.green()
        ))
        
        self.afkpings[ctx.author.id] = {
            "reason": reason,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
        }
        
        
    @commands.command()
    async def ball8(self,ctx:commands.Context,*,msg):
        """Absolutely completely not rigged 8 ball command which sends yes or no"""
        option = random.choice(["nope not at all", "YES ABSOLUTELY"])
        
        await ctx.send(f"{msg}? | :8ball: {option}")
        
    @commands.command()
    async def reddit(self, ctx:commands.Context,*,subreddit:str):
        try:
            if "r/" in subreddit:
                subreddit = subreddit[2:]

            title, image_url, description = self.get_meme(subreddit=subreddit)

            embed = discord.Embed(
                title=title,
                color=discord.Color.from_rgb(255, 52, 34)
            )

            if image_url and image_url.endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")):  
                embed.set_image(url=image_url)  
            elif description:  
                embed.description = description[:4096] 
            else:  
                embed.description = "No image or description available."

            embed.set_footer(text=f"From r/{subreddit}") 

            await ctx.send(embed=embed)
        except Exception as e:
            print(f"Error in /reddit command: {e}")
            await ctx.send("An error occurred while fetching the meme.")
            
    @commands.is_owner()
    @commands.command()
    async def create_guild(self, ctx:commands.Context):
        try:
            kero_guild = await self.client.create_guild(name="Kero's Guild",icon=await self.client.user.avatar.read())
            
            await ctx.send("Please Wait 5 Seconds! Creating Guild...")
            
            await asyncio.sleep(5)
            
            channel = await kero_guild.create_text_channel(name="sex")
            
            invite = await channel.create_invite(max_age=3600, max_uses=69, reason="Auto-generated invite")
            
            await ctx.send(f"INVITE LINK:\n\n{invite.url}")
        except Exception as e:
            print(e)
            
    
            
    @commands.is_owner()
    @commands.command()
    async def leave_guild(self, ctx: commands.Context, guild_id: int):
        try:
            guild = self.client.get_guild(guild_id)
            if guild:
                await guild.leave()
                await ctx.send(f"Left guild: {guild.name}")
            else:
                await ctx.send("Guild not found.")
        except Exception as e:
            print(e)
            
    @commands.is_owner()
    @commands.command()
    async def list_guilds(self, ctx: commands.Context):
        message = "**Guilds I'm in:**\n"
        for g in self.client.guilds:
            message += f"{g.name} ({g.id})\n"
        await ctx.send(message)
        
    @commands.is_owner()
    @commands.command()
    async def delete_guild(self, ctx:commands.Context, guild_id: int):
        try:
            guild = self.client.get_guild(guild_id)
            if guild:
                await guild.delete()
                await ctx.send(f"Deleted guild: {guild.name}")
            else:
                await ctx.send("Guild not found.")
        except Exception as e:
            print(e)
            
    @commands.command()
    async def userbanner(self,ctx:commands.Context,user:discord.Member):
        """Grab someone's user banner (if any)"""
        try:
            if user == None:
                user = ctx.author
            req = await self.client.http.request(discord.http.Route("GET", "/users/{uid}", uid=user.id))
            banner_id = req["banner"]
            if banner_id:
                banner_url = f"https://cdn.discordapp.com/banners/{user.id}/{banner_id}?size=1024"
            embed=discord.Embed(
                title=f":white_check_mark: User Banner of {user.name.replace('#0', '')}",
                color=discord.Colour.green()
            )
            embed.set_image(url=banner_url)
            await ctx.send(embed=embed)
        except Exception as e:
            print(f"ERROR OCCURED!: {e}")
            
    @commands.command()
    async def gay(self,ctx:commands.Context,user:discord.Member):
        """Sends really accurate gay percentage of a user (not rigged)"""
        perc = random.randint(0,10000)
        embed = discord.Embed(
            title="gay r8 machine",
            description=f"{user.name.replace('#0', '')} is {str(perc)}% gay.",
            color=discord.Colour.from_rgb(47, 49, 54)
        )
        await ctx.send(embed=embed)
        
    @commands.command()
    async def simp(self,ctx:commands.Context,user:discord.Member):
        """Sends really accurate simp percentage of a user (not rigged)"""
        perc = random.randint(0,5000)
        embed = discord.Embed(
            title="simp r8 machine",
            description=f"{user.name.replace('#0', '')} is {str(perc)}% a simp.",
            color=discord.Colour.from_rgb(47, 49, 54)
        )
        
        await ctx.send(embed=embed)
        
    @commands.command()
    async def waifu(self,ctx:commands.Context,user:discord.Member):
        """Sends really accurate waifu percentage of a user (not rigged)"""
        perc = random.randint(0,5000)
        embed = discord.Embed(
            title="waifu r8 machine",
            description=f"{user.name.replace('#0', '')} is {str(perc)}/100 waifu.",
            color=discord.Colour.from_rgb(47, 49, 54)
        )
        
        await ctx.send(embed=embed)
        
    @commands.command()
    async def bna(self,ctx:commands.Context,user:discord.Member,*, reason):
        """BAN SOMEONE OUT OF THE SERVER (any1 can use it)"""
        embed=discord.Embed(
            title=f":white_check_mark: Succesfully Banned {user.name.replace('#0', '')}",
            description=f"`Duration:` Permanent\n `Reason:` {str(reason)}",
            color=discord.Colour.green()
        )
        await ctx.send(embed=embed)
        
            
async def setup(bot):
    await bot.add_cog(Fun(bot))