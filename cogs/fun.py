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


    @commands.is_owner()
    @commands.command()
    async def about(self,ctx:commands.Context):
        await ctx.send("my mother is kloudy and my father is hero (my name is \"Kero\" for a reason ffs)")
        
    @commands.command()
    async def avatar(self, ctx, member: discord.Member):
        """Grabs someone's profile picture in the server."""
        pfpEmbed = discord.Embed(
            title=":white_check_mark: Profile Photo of " + str(member),
            color=discord.Colour.green()
        )
        pfpEmbed.set_image(url=member.avatar)
        await ctx.send(embed=pfpEmbed)
        
    @commands.command()
    async def icon(self, ctx:commands.Context):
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
    async def say(self, ctx:commands.Context,*, msg):
        """(personal favourite) make the bot say something"""
        await ctx.message.delete()
        if "@everyone" in msg or "@here" in msg:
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

            
    @commands.command()
    async def banner(self,ctx:commands.Context,user:discord.Member):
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
    async def bna(self,ctx:commands.Context,user:discord.Member,*, reason = "No reason provided"):
        """BAN SOMEONE OUT OF THE SERVER (any1 can use it)"""
        embed = discord.Embed(
            title=f"<:tick:1352674451099095180> Successfully Banned `{user.name}`!",
            description="You should use `$cases <userid/user>` to check out their entire case list! <:silly:1352921704376045638>",
            color=discord.Color.green()
        )
        
        embed.add_field(name="Ban Details:", value=f"Name: `{user.name}`\nBans: `69`\nUser ID: `{user.id}`\nReason: `{reason}`")
        embed.set_footer(text="This is a joke! Not a real ban")
        
        await ctx.send(embed=embed)
    
    @commands.command()
    async def activity(self, ctx:commands.Context, user:discord.Member = None):
        try:
            if not user:
                user = ctx.author

            if not user.activity:
                await ctx.send(f"{user.display_name} is not doing anything right now.")
                return

            activity_type = ""
            if user.activity.type.name == "listening":
                activity_type = "Listening to"
            elif user.activity.type.name == "playing":
                activity_type = "Playing"
            elif user.activity.type.name == "competing":
                activity_type = "Competing in"
            elif user.activity.type.name == "streaming":
                activity_type = "Streaming"
            elif user.activity.type.name == "watching":
                activity_type = "Watching"
            elif user.activity.type.name == "custom":
                activity_type = "Custom Status"
                status = user.activity.state or "No text"
                emoji = user.activity.emoji
                status_text = f"{emoji} {status}" if emoji else status
            elif user.activity.type.name == "unknown":
                activity_type = "Doing something unknown"

            if activity_type == "Custom Status":
                description = status_text
            elif activity_type == "Listening to":
                description = f"{activity_type} `{getattr(user.activity, 'title', 'Unknown')}`\nby `{', '.join(artist for artist in user.activity.artists)}`\nFrom: `{user.activity.album.title() if user.activity.album.title() else "Unknown"}`"
            else:
                description = f"{activity_type} {user.activity.name or 'N/A'}"

            embed = discord.Embed(
                title=f"{user.display_name}'s Activity",
                description=description,
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            
            if hasattr(user.activity, "details") and user.activity.details:
                embed.add_field(name="Details", value=user.activity.details, inline=False)

            if hasattr(user.activity, "state") and user.activity.state:
                embed.add_field(name="State", value=user.activity.state, inline=False)

            if getattr(user.activity, "duration", None) and not isinstance(user.activity, discord.Spotify):
                duration = user.activity.duration
                total_seconds = int(duration.total_seconds())
                minutes, seconds = divmod(total_seconds, 60)
                hours, minutes = divmod(minutes, 60)

                parts = []
                if hours:
                    parts.append(f"{hours}h")
                if minutes:
                    parts.append(f"{minutes}m")
                parts.append(f"{seconds}s")
                formatted_duration = " ".join(parts)

                embed.add_field(name="Duration", value=formatted_duration, inline=False)
                large_image = getattr(user.activity, "large_image_url", None)
                small_image = getattr(user.activity, "small_image_url", None)
                if large_image:
                    embed.set_image(url=large_image)
                elif small_image:
                    embed.set_thumbnail(url=small_image)

            elif isinstance(user.activity, discord.Spotify):
                start_time = user.activity.start
                end_time = user.activity.end
                now = datetime.datetime.now(datetime.timezone.utc)

                if start_time and end_time:
                    total_duration = end_time - start_time
                    elapsed_duration = now - start_time
                    elapsed_seconds = int(elapsed_duration.total_seconds())
                    total_seconds = int(total_duration.total_seconds())

                    def format_time(seconds):
                        minutes, seconds = divmod(seconds, 60)
                        return f"{minutes}:{str(seconds).zfill(2)}"

                    formatted_time = f"`{format_time(elapsed_seconds)} / {format_time(total_seconds)}`"
                    embed.add_field(name="Progress", value=formatted_time, inline=False)
                    if user.activity.album_cover_url:
                        embed.set_image(url=user.activity.album_cover_url)
                    
                    
            
            small_icon = getattr(user.activity, "small_image_url", None)
            icon_url = "https://cdn-icons-png.flaticon.com/512/174/174872.png" if activity_type == "Listening to" else small_icon or "https://static.vecteezy.com/system/resources/previews/018/930/718/non_2x/discord-logo-discord-icon-transparent-free-png.png"
            
            embed.set_author(
                name=activity_type,
                icon_url=icon_url
            )
            embed.timestamp = user.activity.created_at
            
            await ctx.send(embed=embed)
        except Exception as e:
            print(e)
            
async def setup(bot):
    await bot.add_cog(Fun(bot))