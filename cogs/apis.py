import datetime
import random
import re
import shlex
import time
from urllib.parse import parse_qs, quote, unquote, urlparse
from bs4 import BeautifulSoup
import discord
from discord.ext import commands
import feedparser
import requests
import wikiquote

from imports.resourcefinder import Resource

class PaginationView(discord.ui.View):
    def __init__(self, posts: list, footer:str =None, description:str = None):
        super().__init__(timeout=None)
        self.posts = posts
        self.page = 0
        self.footer = footer
            
        self.description = description
        
        if len(posts) <= 1:
            for child in self.children:
                if isinstance(child, discord.ui.Button) and (child.label == ">" or child.label == ">>"):
                    child.disabled = True

    def render_embed(self, title, image_url, subreddit=None, link = None):
        embed = discord.Embed(
            title=title,
            color=discord.Color.from_rgb(255, 52, 34)
        )

        embed.set_image(url=image_url)

        # Logic for footer fallback
        if subreddit:
            footer_text = f"Page {self.page+1}/{len(self.posts)} - From r/{subreddit}"
        elif self.footer:
            footer_text = f"Page {self.page+1}/{len(self.posts)} - {self.footer}"
        else:
            footer_text = f"Page {self.page+1}/{len(self.posts)}"

        embed.set_footer(text=footer_text)

        if self.description is not None:
            embed.description = self.description
        elif link:
            embed.description = f"🔗 {link}"

        return embed
    
    def get_post_details(self, post):
        return post.get('title', None), post.get('url', None), post.get('subreddit', None), post.get('postLink', None)
    
    def refresh_buttons(self):
        total_pages = len(self.posts)

        for item in self.children:
            if not isinstance(item, discord.ui.Button):
                continue

            if item.label == "<<":
                item.disabled = self.page == 0
            elif item.label == "<":
                item.disabled = self.page == 0
            elif item.label == ">":
                item.disabled = self.page >= total_pages - 1
            elif item.label == ">>":
                item.disabled = self.page >= total_pages - 1
    
    @discord.ui.button(style=discord.ButtonStyle.blurple, label="<<", disabled=True)
    async def first_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if self.page != 0:
            self.page = 0
            
            post = self.posts[self.page]

            title, image_url, subreddit, link = self.get_post_details(post)
            
            self.page = 0
            
            embed=self.render_embed(title, image_url, subreddit, link)
            
            if post.get("error", None):
                embed.description = post.get("error", None)
                embed.color = discord.Color.red()
                
            self.refresh_buttons()
            await inter.response.edit_message(embed=embed, view=self)
            
    @discord.ui.button(style=discord.ButtonStyle.blurple, label="<", disabled=True)
    async def back_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if self.page != 0:
            self.page -= 1
            
            post = self.posts[self.page]
            
            title, image_url, subreddit, link = self.get_post_details(post)
            
            embed=self.render_embed(title, image_url, subreddit, link)
            
            if post.get("error", None):
                embed.description = post.get("error", None)
                embed.color = discord.Color.red()
                
            self.refresh_buttons()
            await inter.response.edit_message(embed=embed, view=self)
            
    @discord.ui.button(style=discord.ButtonStyle.blurple, label=">")
    async def next_page(self, inter:discord.Interaction, button: discord.ui.Button):
        try:
            if self.page < len(self.posts)-1:
                self.page += 1
                
                post = self.posts[self.page]
                
                title, image_url, subreddit, link = self.get_post_details(post)
                
                embed=self.render_embed(title, image_url, subreddit, link)
                
                if post.get("error", None):
                    embed.description = post.get("error", None)
                    embed.color = discord.Color.red()
                    
                self.refresh_buttons()
                await inter.response.edit_message(embed=embed, view=self)
        except Exception as e:
            print(e)
            await inter.response.edit_message("An error occured!", view=self)
            
    @discord.ui.button(style=discord.ButtonStyle.blurple, label=">>")
    async def last_page(self, inter:discord.Interaction, button: discord.ui.Button):
        if self.page < len(self.posts)-1:
            self.page = len(self.posts)-1
            
            post = self.posts[self.page]
            
            title, image_url, subreddit, link = self.get_post_details(post)
            
            embed=self.render_embed(title, image_url, subreddit, link)
            
            if post.get("error", None):
                embed.description = post.get("error", None)
                embed.color = discord.Color.red()
                
            self.refresh_buttons()
            await inter.response.edit_message(embed=embed, view=self)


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
  
class APIs(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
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
        
    def duckduckgo_search(query):
        headers = {"User-Agent": "Mozilla/5.0"}
        url = f"https://html.duckduckgo.com/html/?q={quote(query)}"

        try:
            response = requests.get(url, headers=headers, timeout=5)
            soup = BeautifulSoup(response.text, "html.parser")
            results = soup.find_all("a", class_="result__a", limit=10)

            output = []
            for r in results:
                title = r.text.strip()
                raw_link = r["href"]
                parsed = urlparse(raw_link)
                real_link = unquote(parse_qs(parsed.query).get("uddg", [""])[0])

                # Try to extract the snippet/abstract
                snippet = "No description available"
                parent_div = r.find_parent("div", class_="result")
                if parent_div:
                    snippet_tag = parent_div.find("a", class_="result__snippet")
                    # Some versions use <div class="result__snippet"> instead of <a>
                    if not snippet_tag:
                        snippet_tag = parent_div.find("div", class_="result__snippet")
                    if snippet_tag:
                        snippet = snippet_tag.text.strip()

                output.append({
                    "title": title,
                    "link": real_link,
                    "abstract": snippet
                })

            return output
        except Exception as e:
            print(f"[DuckDuckGo Error] {e}")
            return []
    
    def get_wikiquote(self, name: str):
        try:
            # Try exact match first
            quotes = wikiquote.quotes(name, max_quotes=5)
            if quotes:
                return random.choice(quotes), name
        except wikiquote.utils.DisambiguationPageException as e:
            print(f"[KERO] Disambiguation: {e}")
            # Try to pick best match from disambiguation list
            for option in e.args[0]:
                if name.lower() in option.lower():
                    try:
                        quotes = wikiquote.quotes(option, max_quotes=5)
                        if quotes:
                            return random.choice(quotes), option
                    except Exception as inner_e:
                        print(f"[KERO] Inner disambiguation error: {inner_e}")
        except Exception as e:
            print(f"[KERO] Wikiquote direct fetch failed: {e}")
        
        try:
            matches = wikiquote.search(name)
            if matches:
                print(f"[KERO] Search matches for '{name}': {matches}")
                # Try to find a more relevant match
                for match in matches:
                    if name.lower() in match.lower():
                        try:
                            quotes = wikiquote.quotes(match, max_quotes=5)
                            if quotes:
                                return random.choice(quotes), match
                        except Exception as e:
                            print(f"[KERO] Match '{match}' failed: {e}")
                
                # fallback to first if nothing fits better
                try:
                    quotes = wikiquote.quotes(matches[0], max_quotes=5)
                    if quotes:
                        return random.choice(quotes), matches[0]
                except Exception as e:
                    print(f"[KERO] Fallback search failed: {e}")
        except Exception as e:
            print(f"[KERO] Wikiquote search error: {e}")
        
        # Final fallback
        return self.get_quote(name)
        
    def get_quote(self, mode: str):
        if not mode or mode.lower() in ("kanye", "kanye west"):
            url = "https://api.kanye.rest"
            source = "kanye"
        elif mode.lower() in ("aot", "attack of titan", "eren", "levi", "mikasa"):
            url = "https://aot-api.vercel.app/quote"
            source = "aot"
        else:
            url = "https://api.breakingbadquotes.xyz/v1/quotes/"
            source = "bb"

        resp = requests.get(url)
        if resp.status_code != 200:
            return "Error getting quote.", "err"

        data = resp.json()

        if source == "kanye":
            return data["quote"], "Kanye West"
        elif source == "aot":
            return data["quote"], data["author"]
        elif source == "bb":
            return data[0]["quote"], data[0].get("author", "Unknown")
        
        
    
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
    
    def get_meme(self, subreddit:str, is_owner: bool):
        
        subreddit = subreddit if subreddit else "all"
        
        url = f"https://meme-api.com/gimme/{subreddit}/10"
        try:
            response = requests.get(url, timeout=5)
            
            if response.status_code != 200:
                
                return [{
                    "title": "Meme Not Found",
                    "url": "https://i.ibb.co/KJXWWmk/Untitled-32.png",  # Placeholder image
                    "error": f"HTTP {response.status_code}"
                }]

            try:
                data = response.json()
            except ValueError:
                return [{
                    "title": "Post Not Found",
                    "url": "https://i.ibb.co/KJXWWmk/Untitled-32.png",  # Placeholder image
                    "error": f"No Post was found"
                }]


            # Check for API-specific error messages
            if "message" in data:
                
                return [{
                    "title": "Post Error",
                    "url": "https://i.ibb.co/KJXWWmk/Untitled-32.png",  # Placeholder image
                    "error": f"Error Message: {data['message']}"
                }]

            posts = data.get("memes", [])
            if not is_owner:
                posts = [post for post in posts if not post.get("nsfw", False)]
                
            if not posts:
                return [{
                    "title": "🔞 No SFW Posts",
                    "url": "https://i.ibb.co/KJXWWmk/Untitled-32.png",  # Placeholder image
                    "error": f"No SFW Posts were found."
                }]

            
            # Continue as normal
            return posts

        except Exception as e:
            print(f"Error fetching meme: {e}")
            return [{
                "title": "Meme Not Found",
                "url": "https://i.ibb.co/KJXWWmk/Untitled-32.png",
                "error": "An unexpected error occurred while fetching memes."
            }]
        
    @commands.command()
    async def reddit(self, ctx:commands.Context,*,subreddit:str=None):
        try:
            if subreddit and "r/" in subreddit:
                subreddit = subreddit[2:]
                
            def is_owner():
                return (ctx.author.id == 725371378517147668)
            
            
            
            posts = self.get_meme(subreddit=subreddit, is_owner=is_owner())

            view = PaginationView(posts=posts)
            
            first = posts[0]

            embed = view.render_embed(first['title'], first['url'], first['subreddit'], first['postLink'])
            
            
            await ctx.send(embed=embed, view=view)
        except Exception as e:
            print(e)
        
            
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
        
    @commands.is_owner()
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
            
    @commands.command()
    async def fact(self, ctx:commands.Context):
        """Very Useful Facts"""
        try:
            
            url = "https://uselessfacts.jsph.pl/api/v2/facts/random"
            resp = requests.get(url)
            
            if resp.status_code != 200:
                await ctx.send("Did you know: Your mom actually slept with exactly 90 femboys?\n||URL did not respond correctly! sorry for the roast||")
                return
            
            data = resp.json()
            text = data['text']
            
            await ctx.send(text)
        except Exception as e:
            print(e)
            
    @commands.command()
    async def quote(self, ctx:commands.Context,*, mode:str=None):
        try:
            
            if not mode or  mode.lower() in ("aot", "attack of titan", "eren", "levi", "mikasa", "kanye", "kanye west", "bb", "breaking bad", "breaking_bad"):
                strquote, author = self.get_quote(mode)
            else:
                strquote, author = self.get_wikiquote(mode)
            
            await ctx.send(f"*❝{strquote}❞*\n-{author}")
            
        except Exception as e:
            print(e)
        

async def setup(bot):
    await bot.add_cog(APIs(bot))