import asyncio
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
from urllib.parse import parse_qs, quote, unquote, urlparse
import aiohttp
import re
import discord
from discord.ext import commands
import praw
import requests
from imports.jsonloaders import DBManager
import feedparser
from bs4 import BeautifulSoup

from imports.resourcefinder import Resource
     
class LyricsFetcher:
    def __init__(self, genius_token):
        self.API_TOKEN = genius_token
        self.AUDD_TOKEN = "2519c9d67cf7a4dfb5b50110de23c39d"

    def _sanitize(self, text):
        norm = re.sub(r'\s+', ' ', text.lower().strip())
        exceptions = {
            "the weeknd": "weeknd",
            "the beatles": "beatles",
            "rolling stones": "rollingstones",
            "guns n' roses": "gunsnroses",
            "ac/dc": "acdc",
            "p!nk": "pink",
        }
        if norm in exceptions:
            return exceptions[norm]
        return norm

    def _normalize_lyrics_spacing(self, text: str) -> str:
        paragraphs = re.split(r'(?:\r?\n){3}', text.strip())
        joined_paragraphs = []
        for para in paragraphs:
            lines = [line.strip() for line in para.splitlines() if line.strip()]
            if lines:
                joined_paragraphs.append("\n".join(lines))
        return "\n\n".join(joined_paragraphs)

    def _scrape_lyrics_ovh(self, artist: str, title: str) -> str:
        try:
            url = f"https://api.lyrics.ovh/v1/{quote(artist)}/{quote(title)}"
            print(f"[KERO] Lyrics Link: {url}")
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                raw_lyrics = data.get("lyrics", "").strip()
                if raw_lyrics:
                    return self._normalize_lyrics_spacing(raw_lyrics)
                else:
                    print("[KERO] OVH returned empty lyrics.")
                    return None
            else:
                print(f"[KERO] OVH error: {response.status_code}")
                return None
        except Exception as e:
            print(f"[KERO] OVH lyrics error: {e}")
            return None

    def _generate_azlyrics_url(self, artist: str, title: str) -> str:
        artist = artist.lower().split(" feat")[0]
        artist = self._sanitize(artist)
        artist = re.sub(r'[^a-z0-9]', '', artist)
        title = re.sub(r'[^a-z0-9]', '', title.lower())
        return f"https://www.azlyrics.com/lyrics/{artist}/{title}.html"

    def _scrape_azlyrics(self, artist, title):
        url = self._generate_azlyrics_url(artist, title)
        print("[KERO] Song URL:", url)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
            "Referer": "https://www.google.com/"
        }

        try:
            response = requests.get(url, headers=headers)
            print("[KERO] Response status:", response.status_code)
            print("[KERO] Response length:", len(response.text))
            if response.status_code != 200:
                return None

            if "request for access" in response.text.lower():
                print("[KERO] AZLyrics blocked the request.")
                return None

            soup = BeautifulSoup(response.text, "html.parser")
            divs = [div for div in soup.find_all("div") if not div.attrs]
            for div in divs:
                text = div.get_text(separator="\n").strip()
                if len(text.splitlines()) > 5:
                    return self._normalize_lyrics_spacing(text)

            print("[KERO] AZLyrics: Lyrics not found in HTML.")
            return None
        except Exception as e:
            print(f"[KERO] AZLyrics error: {e}")
            return None

    def _scrape_genius_page(self, url):
        headers = {"User-Agent": "Mozilla/5.0"}
        try:
            response = requests.get(url, headers=headers)
            if response.status_code != 200:
                print(f"[KERO] Genius HTTP error: {response.status_code}")
                return None

            soup = BeautifulSoup(response.text, "html.parser")
            containers = soup.find_all("div", {"data-lyrics-container": "true"})
            if not containers:
                print("[KERO] Genius: No lyrics container found.")
                return None

            lyrics = "\n".join([c.get_text(separator="\n").strip() for c in containers])
            return self._normalize_lyrics_spacing(lyrics)
        except Exception as e:
            print(f"[KERO] Genius scrape error: {e}")
            return None
        
    def _scrape_lyrics_from_audd(self, artist, title):
        q = f"{artist} {title}"
        url = "https://api.audd.io/findLyrics"
        response = requests.get(url, params={"q": q, "api_token": self.AUDD_TOKEN})
        data = response.json()
        
        if data.get("status") == "success" and data.get("result"):
            return data["result"][0]["lyrics"]
        return None

    def _get_song_info(self, song_id):
        url = f"https://api.genius.com/songs/{song_id}"
        headers = {"Authorization": f"Bearer {self.API_TOKEN}"}
        response = requests.get(url, headers=headers)
        data = response.json()
        song_data = data['response']['song']
        return {
            'title': song_data['title'],
            'artist': song_data['primary_artist']['name'],
            'url': song_data['url'],
            'image': song_data['song_art_image_url']
        }

    def get_song(self, query):
        try:
            url = "https://api.genius.com/search"
            headers = {"Authorization": f"Bearer {self.API_TOKEN}"}
            params = {"q": query}
            response = requests.get(url=url, headers=headers, params=params)
            data = response.json()
            result = data['response']['hits'][0]['result']
            return self._get_song_info(result['id'])
        except Exception as e:
            print(f"[KERO] Genius search error: {e}")
            return None

    def scrape_lyrics(self, artist, title, query, genius_url=None):
        try:
            artist = artist or "unknown"
            title = title or query

            # 1. Try AudD API first
            lyrics = self._scrape_lyrics_from_audd(artist, title)
            if lyrics:
                print("[KERO] Lyrics found via AudD API.")
                return lyrics

            # 2. Try OVH API
            lyrics = self._scrape_lyrics_ovh(artist, title)
            if lyrics:
                print("[KERO] Lyrics found via OVH.")
                return lyrics

            # 3. Try AZLyrics
            print("[KERO] OVH failed, going to AZLyrics...")
            time.sleep(random.uniform(1.0, 1.8))
            lyrics = self._scrape_azlyrics(artist, title)
            if lyrics:
                print("[KERO] Fallback successful (AZLyrics)")
                return lyrics

            # 4. Try Genius HTML
            if genius_url:
                print("[KERO] AZLyrics failed, trying Genius HTML fallback...")
                time.sleep(random.uniform(1.0, 1.8))
                lyrics = self._scrape_genius_page(genius_url)
                if lyrics:
                    print("[KERO] Fallback successful (Genius HTML)")
                    return lyrics

            print("[KERO] All sources failed.")
            return None

        except Exception as e:
            print(f"[KERO] scrape_lyrics error: {e}")
            return None
        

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
        self.API_TOKEN = "-vLQn_yO9W6hc1PIbJl6ousiedLXGLHZWl33mw8rNG7eus53LvlP1hu5MZf-6dzN"
        
        
    def get_image_from_file(self, filename: str) -> discord.File:
        path = Resource.get_image(filename)
        file = discord.File(path, filename="file.png")
        
        return file
        
    def parse_time(self, time_str: str) -> int:
        """Parses time like 10s, 5m, 2h, 1d into seconds"""
        units = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        if time_str[-1] not in units:
            raise ValueError("Invalid unit")
        try:
            amount = int(time_str[:-1])
        except:
            raise ValueError("Invalid amount")
        return amount * units[time_str[-1]]
        
    async def get_urban(self, query):
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.urbandictionary.com/v0/define?term={query}") as resp:
                if resp.status != 200:
                    return None
                
                data = resp.json()
                
        return data["list"][0]
                
    def get_image(self, title: str):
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
        img_url = self.get_image(chosen_entry.title)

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
        if "@everyone" in msg or "@here" in msg or "1291141108407210066" in msg:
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
    async def add_command(self, ctx:commands.Context, command: str,*, response: str):
        try:
            if "@everyone" in response or "@here" in response or "1291141108407210066" in response:
                response = ctx.author.display_name + " forgot they can't get bitches."
                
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
    async def remind(self, ctx: commands.Context, time, *, reason):
        """Set a reminder. Usage: !remind 10m Do homework"""
        try:
            seconds = self.parse_time(time)
        except ValueError:
            await ctx.send("⏱️ Invalid time format. Use something like `10s`, `5m`, `2h`, or `1d`.")
            return

        await ctx.send(f"✅ Okay {ctx.author.mention}, I will remind you in {time} to: **{reason}**")
        await asyncio.sleep(seconds)
        await ctx.send(f"🔔 {ctx.author.mention}, here's your reminder: **{reason}**")
        
    @commands.command()
    async def lyrics(self, ctx: commands.Context, *, query: str):
        print(f"[KERO] Searching for song: {query}")
        msg = await ctx.send("Searching for lyrics... 🎶")
        
        fetcher = LyricsFetcher(self.API_TOKEN)
        
        song_info = fetcher.get_song(query)
        if not song_info:
            print("[KERO] Song not found.")
            return await ctx.send("❌ Couldn't find the song.")

        print(f"[KERO] Song found: {song_info['title']} by {song_info['artist']}")
        print(f"[KERO] Fetching lyrics from: {song_info['url']}")
        
        await msg.edit(content="Song Info aquired, scraping for lyrics... 🎶")
        lyrics = fetcher.scrape_lyrics(title=song_info['title'], artist=song_info["artist"], query=query, genius_url=song_info['url'])
        
        if not lyrics or "Lyrics not found" in lyrics:
            print("[KERO] Lyrics not found.")
            return await ctx.send("❌ Couldn't fetch lyrics.")

        image = song_info.get("image")
        print(f"[KERO] Song art: {image}")

        file = None
        if not image:
            file = self.get_image_from_file("keroalbum")
            image = "attachment://file.png"
            print("[KERO] Using fallback image")

        embed = discord.Embed(
            title=song_info['title'],
            url=song_info['url'],
            description=f"By: `{song_info['artist']}`",
            color=discord.Color.from_rgb(224, 200, 255),
            timestamp=datetime.datetime.now(datetime.timezone.utc)
        )

        if len(lyrics) > 980:
            suffix = "...\n\n`Click the title to see the entire lyrics!`"
            value = lyrics[:1024 - len(suffix)].rstrip() + suffix
        else:
            value = lyrics
            
        embed.add_field(
            name="Lyrics:",
            value=value
        )

        embed.set_footer(
            text="Powered by Genius",
            icon_url="https://d4.alternativeto.net/zZ-Oanw_yqbPByX_jiKgEHmDv11HTxAY9f6VNHIb5GM/rs:fit:280:280:0/g:ce:0:0/exar:1/YWJzOi8vZGlzdC9pY29ucy9yYXAtZ2VuaXVzXzExOTI3Mi5wbmc.png"
        )
        
        embed.set_thumbnail(url=image)

        await msg.delete()
        
        try:
            if file:
                await ctx.send(embed=embed, file=file)
            else:
                await ctx.send(embed=embed)
            print("[KERO] Sent embed successfully.")
        except Exception as e:
            print(f"[KERO] Failed to send embed: {e}")
            await ctx.send("❌ Failed to send lyrics.")
        
async def setup(bot):
    await bot.add_cog(Fun(bot))