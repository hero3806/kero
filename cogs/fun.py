from collections import defaultdict, deque
import datetime
import json
import os
import random
import re
import shlex
import tempfile
import time
import traceback
from urllib.parse import parse_qs, unquote, urljoin, urlparse
import aiohttp
import discord
from discord.ext import commands
import praw
import requests
from imports.jsonloaders import DBManager
import feedparser
from bs4 import BeautifulSoup

from imports.resourcefinder import Resource

class PaginationView(discord.ui.View):
    def __init__(self, activities, user: discord.Member, author_id: int):
        super().__init__(timeout=None)
        self.page = 0
        self.activities = activities
        self.user = user
        self.author_id = author_id
        
    def get_activity_type(self, activity):
        activity_type_map = {
            "listening": "Listening to",
            "playing": "Playing",
            "competing": "Competing in",
            "streaming": "Streaming",
            "watching": "Watching",
            "unknown": "Doing something unknown"
        }
            
        return activity_type_map.get(activity.type.name, "Doing Something")
        
    async def render_page(self, page: int) -> discord.Embed:
        activity = self.activities[page]
        activity_type = self.get_activity_type(activity)

        if activity_type == "Listening to":
            description = f"{activity_type} `{getattr(activity, 'title', 'Unknown')}`\nby `{', '.join(artist for artist in activity.artists)}`\nFrom: `{activity.album.title() if activity.album.title() else "Unknown"}`"
        else:
            description = f"{activity_type} {activity.name or 'N/A'}"

        embed = discord.Embed(
            title=f"{self.user.display_name}'s Activity",
            description=description,
            color=discord.Colour.from_rgb(224, 200, 255)
        )

        if hasattr(activity, "details") and activity.details:
            embed.add_field(name="Details", value=f"`{activity.details}`", inline=False)
        if hasattr(activity, "state") and activity.state:
            embed.add_field(name="State", value=f"`{activity.state}`", inline=False)

        if isinstance(activity, discord.Spotify):
            start_time = activity.start
            end_time = activity.end
            now = datetime.datetime.now(datetime.timezone.utc)
            if start_time and end_time:
                total_duration = end_time - start_time
                elapsed_duration = now - start_time
                def format_time(seconds):
                    minutes, seconds = divmod(int(seconds.total_seconds()), 60)
                    return f"{minutes}:{str(seconds).zfill(2)}"
                formatted_time = f"`{format_time(elapsed_duration)} / {format_time(total_duration)}`"
                embed.add_field(name="Progress", value=formatted_time, inline=False)
                if activity.album_cover_url:
                    embed.set_image(url=activity.album_cover_url)
        else:
            # Show elapsed time if activity has a start timestamp
            if hasattr(activity, "start") and activity.start:
                now = datetime.datetime.now(datetime.timezone.utc)
                elapsed_duration = now - activity.start

                def format_time(td):
                    minutes, seconds = divmod(int(td.total_seconds()), 60)
                    hours, minutes = divmod(minutes, 60)
                    if hours:
                        return f"{hours}h {minutes}m {seconds}s"
                    return f"{minutes}m {seconds}s"

                embed.add_field(name="Duration", value=f"`{format_time(elapsed_duration)}`", inline=False)

            # Set thumbnail if available
            large_image = getattr(activity, "large_image_url", None)
            small_image = getattr(activity, "small_image_url", None)
            if large_image:
                embed.set_thumbnail(url=large_image)
            elif small_image:
                embed.set_thumbnail(url=small_image)

        icon_url = "https://cdn-icons-png.flaticon.com/512/174/174872.png" if activity_type == "Listening to" else "https://i.ibb.co/j9NdsS1b/discord-logo-discord-icon-transparent-free-png.webp"
        embed.set_author(name=activity_type, icon_url=icon_url)
        embed.timestamp = activity.created_at
        embed.set_footer(text=f"Page {page + 1}/{len(self.activities)}")
        return embed
    
    
    @discord.ui.button(label="<<", style=discord.ButtonStyle.blurple)
    async def first_page(self, inter: discord.Interaction, button:discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page == 0:
            await inter.response.defer()
            return
        
        self.page = 0
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label="<-", style=discord.ButtonStyle.blurple)
    async def back(self, inter: discord.Interaction, button:discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page <= 0:
            await inter.response.defer()
            return
        self.page -= 1
        
        embed = await self.render_page(self.page)
        self.page -= 1
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label="->", style=discord.ButtonStyle.blurple)
    async def next_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        if self.page  >= len(self.activities) - 1:
            await inter.response.defer()
            return
        self.page += 1
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)
        
    @discord.ui.button(label=">>", style=discord.ButtonStyle.blurple)
    async def last_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if inter.user.id != self.author_id:
            await inter.response.send_message("You cannot interact with this message.", ephemeral=True)
            return
        
        if self.page == len(self.activities)-1:
            await inter.response.defer()
            return
        
        self.page = len(self.activities)-1
        embed = await self.render_page(self.page)
        await inter.response.edit_message(embed=embed, view=self)
        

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
        self.db = DBManager()
        self.country_language_map = {
            "united states": ("US", "en"),
            "usa": ("US", "en"),
            "india": ("IN", "en"),
            "united kingdom": ("GB", "en"),
            "uk": ("GB", "en"),
            "canada": ("CA", "en"),
            "australia": ("AU", "en"),
            "south korea": ("KR", "ko"),
            "korea": ("KR", "ko"),
            "japan": ("JP", "ja"),
            "germany": ("DE", "de"),
            "france": ("FR", "fr"),
            "italy": ("IT", "it"),
            "spain": ("ES", "es"),
            "mexico": ("MX", "es"),
            "brazil": ("BR", "pt"),
            "china": ("CN", "zh-CN"),
            "taiwan": ("TW", "zh-TW"),
            "russia": ("RU", "ru"),
            "netherlands": ("NL", "nl"),
            "sweden": ("SE", "sv"),
            "norway": ("NO", "no"),
            "denmark": ("DK", "da"),
            "turkey": ("TR", "tr"),
            "indonesia": ("ID", "id"),
            "israel": ("IL", "he"),
            "ukraine": ("UA", "uk"),
            "south africa": ("ZA", "en"),
            "argentina": ("AR", "es"),
            "singapore": ("SG", "en"),
            "pakistan": ("PK", "en"),
            "philippines": ("PH", "en"),
            "poland": ("PL", "pl"),
            "bulgaria": ("BG", "bg"),
        }
        
    
    def get_article_image(self, title: str):
        try:
            query = "+".join(title.split())
            headers = {"User-Agent": "Mozilla/5.0"}
            search_url = f"https://duckduckgo.com/html/?q={query}"

            response = requests.get(search_url, headers=headers)
            soup = BeautifulSoup(response.text, "html.parser")

            # Find the real first result link (wrapped in /l/?uddg=...)
            result = soup.find("a", class_="result__a")
            if not result:
                return None

            raw_link = result.get("href")

            # DuckDuckGo result links look like: /l/?uddg=https%3A%2F%2Fexample.com
            if "/l/?" in raw_link:
                parsed = urlparse(raw_link)
                query_dict = parse_qs(parsed.query)
                if "uddg" in query_dict:
                    real_url = unquote(query_dict["uddg"][0])
                else:
                    real_url = "https://duckduckgo.com" + raw_link
            else:
                real_url = raw_link

            # Fetch the real article
            article_resp = requests.get(real_url, headers=headers, timeout=5)
            article_soup = BeautifulSoup(article_resp.text, "html.parser")

            # Extract og:image
            image_tag = article_soup.find("meta", property="og:image")
            if image_tag and image_tag.get("content"):
                return image_tag["content"]

            return None
        except Exception as e:
            print(f"[Title Search Error] {e}")
            return None
    
    def get_news_rss(self, keyword=None, region="south korea"):
        country_code, language = self.country_language_map.get(region.lower(), ("US", "en"))

        print(keyword)
        
        query = region or "world"
        url = (
            f"https://news.google.com/rss/search?"
            f"q={query}&hl={language}&gl={country_code}&ceid={country_code}:{language}"
        )
        
        feed = feedparser.parse(url)
        today = datetime.datetime.now(datetime.timezone.utc).date()  # or use local time with .now().date()

        # Filter entries by today's date
        todays_entries = [
            entry for entry in feed.entries
            if "published_parsed" in entry and time.gmtime(time.mktime(entry.published_parsed)).tm_yday == today.timetuple().tm_yday
        ]

        if not todays_entries:
            return None


        chosen_entry = random.choice(feed.entries[:10])  # pick first
        img_url = self.get_article_image(chosen_entry.title)

        news_items = {
            "title": chosen_entry.title,
            "link": chosen_entry.link,
            "published": chosen_entry.published,
            "image": img_url
        }
            
        return news_items
    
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
    async def on_ready(self):
        await self.db.connect()
        print("Bot connected to PostgreSQL")
        
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return

        # Custom Commands
        if message.content.startswith("$"):
            command_name = message.content[1:].split(" ")[0]
            record = await self.db.fetch_command(message.guild.id, command_name)
            if record:
                await message.channel.send(record["response"])
                return  # 🚫 Stop here to prevent normal commands from running
        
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
    
    @commands.command(name="activity", aliases=["ac"])
    async def activity(self, ctx:commands.Context, user:discord.Member = None):
        try:
            if not user:
                user = ctx.author

            activity = next((a for a in user.activities if a.type.name != "custom"), None)
            if not activity:
                await ctx.send(f"{user.display_name} is not doing anything right now.")
                return

            
            view = PaginationView(activities=user.activities, user=user, author_id=ctx.author.id)
            embed = await view.render_page(0)
            await ctx.send(embed=embed, view=view)
        except Exception as e:
            print(e)
            
    @commands.command()
    async def add_command(self, ctx:commands.Context, command: str,*, response: str):
        try:
            if "@everyone" in response or "@here" in response or "1291141108407210066" in response:
                response = ctx.author.display_name + "forgot they can't get bitches."
                
            await self.db.add_command(ctx.guild.id, command, response)
            await ctx.send(f":white_check_mark: Command `${command}` added.")
        except Exception as e:
            print(e)
        
    @commands.command()
    async def remove_command(self, ctx:commands.Context, command: str):
        try:
            await self.db.delete_command(ctx.guild.id, command)
            await ctx.send(f":white_check_mark: Command `${command}` deleted.")
        except Exception as e:
            print(e)
            
    @commands.command()
    async def create_image(self, ctx:commands.Context,*, prompt):
        msg = await ctx.send("🖼️ Creating image... (This might take upto ~5 minutes)")
        
        image_url = self.get_ai_image(prompt)
        
        if not image_url:
            await msg.edit(content="An error occured, please try again later")
            return
        
        print(image_url)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(image_url) as resp:
                if resp.status != 200:
                    await msg.edit(content="Failed to fetch image.")
                    return

                # Save image to a temporary file
                with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp_file:
                    tmp_file.write(await resp.read())
                    tmp_file_path = tmp_file.name

        # Send the file as an attachment
        file = discord.File(tmp_file_path, filename="generated.png")
        await msg.edit(content=f"Image generated for: `{prompt}`", attachments=[file])
        
    @commands.command()
    async def news(self, ctx:commands.Context, *, args: str = None):
        try:
            args = args or '"south korea"'
            parts = shlex.split(args)

            country = parts[0].lower()
            query = " ".join(parts[1:]) if len(parts) > 1 else ""
            
            print("country="+ country)
            print("query="+ query)
            
            msg = await ctx.send("📰 Getting the latest news...")
            
            if country not in self.country_language_map.keys():
                countries = f"`{", ".join(country for country in self.country_language_map.keys())}`"
                
                await msg.edit(content=f"This is not a valid country!\nHere is an entire country list available.\n\n{countries}")
                return
            
            print("Getting news feed...")
            
            if query == "":
                news_feed = self.get_news_rss(region=country)
            else:
                news_feed = self.get_news_rss(query, country)
                
            print("News feed aquired!")
            
            embed = discord.Embed(
                title=news_feed["title"],
                url=news_feed["link"],
                description=f"Published on: `{news_feed["published"]}`"
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            embed.set_footer(text="Powered by Google News", icon_url="https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/Google_News_icon.svg/1200px-Google_News_icon.svg.png")
            image_path = news_feed.get("image")

            await msg.delete()
            
            if image_path:
                embed.set_image(url=image_path)
                await ctx.send(embed=embed)
            else:
                fallback_path = Resource.get_image("keronews")
                file = discord.File(fallback_path, filename="keronews.png")
                embed.set_image(url="attachment://keronews.png")
                
                await ctx.send(embed=embed, file=file)
                
        except Exception as e:
            print(e)
    
    @commands.command()
    async def insult(self, ctx:commands.Context):
        replying_to = ctx.message.reference.resolved
        
        if not replying_to:
            await ctx.send("if you wanna insult, do it right cuh")
            return
        
        await ctx.message.delete()
        
        async with aiohttp.ClientSession() as session:
            async with session.get("https://evilinsult.com/generate_insult.php?lang=en&type=json") as resp:
                if resp.status != 200:
                    await ctx.send("couldn't cook up a fire insult gng, mb")
                    return
                
                data = await resp.json()
                insult = data.get("insult", "ur not skibidi w insult")
                
                banned_words = ["christian", "muslim", "jew", "hitler", "god", "jesus", "christian", "faggot", "blasmephy", "christianity", "christ", "antichrist"]
                if any(word in insult.lower() for word in banned_words):
                    insult = "ur lucky that the insult was too offensive for meh"
                
                await replying_to.reply(insult)
                
async def setup(bot):
    await bot.add_cog(Fun(bot))