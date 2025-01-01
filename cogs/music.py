import asyncio
from collections import defaultdict
import logging
import discord.opus
import discord
import traceback
import spotipy
from yt_dlp import YoutubeDL
from discord.ext import commands
from discord import FFmpegPCMAudio
from discord.utils import get
from discord.ui import View
from spotipy.oauth2 import SpotifyClientCredentials


queues = {}
currentSong = None
opus_path = "/opt/homebrew/Cellar/opus/1.5.2/lib/libopus.dylib"
    
    
class PaginationView(View):
    def __init__(self, data, current_song, maximum=12):
        super().__init__()
        self.data = data
        self.currentSong = current_song
        self.pg = 1
        self.maximum = maximum
    async def send(self, ctx):
        self.message = await ctx.send(view=self)
        self.currentSong = self.currentSong  # Fix this line
        await self.update_message(self.data[:self.maximum])
        
    def embed(self,data):
        embed = discord.Embed(title="Current Queue:")
        embed.add_field(
            name="__Currently Playing:__",
            value=f"- [{self.currentSong['title']}]({self.currentSong['webpage_url']})" if self.currentSong else "None",
            inline=False
        )
        if data:
            queue_items = "\n".join(
                f"**{i + 1 + (self.pg - 1) * self.maximum}**. [{item.get('title', 'Unknown')}]({item.get('webpage_url', '')}) by {item.get('uploader', 'Unknown')}"
                for i, item in enumerate(data)
            )
            embed.add_field(name="__Queue:__", value=queue_items, inline=False)
        else:
            embed.add_field(name="__Queue:__", value="No songs in the queue.", inline=False)
        return embed
    
    async def update_message(self,data):
        self.update_buttons()
        
        if not data:
            embed = self.embed(data=[])
        else:
            from_item = (self.pg - 1) * self.maximum
            until_item = min(len(data), self.pg * self.maximum)
            embed = self.embed(data[from_item:until_item])
        await self.message.edit(embed=self.embed(data), view=self)
        
    def update_buttons(self):
        if self.pg == 1:
            self.first_page_button.disabled = True
            self.prev_page_button.disabled = True
        else:
            self.first_page_button.disabled = False
            self.prev_page_button.disabled = False
            
        if self.pg == int(len(self.data)/self.maximum) + 1:
            self.last_page_button.disabled= True
            self.next_button.disabled = True
        else:    
            self.last_page_button.disabled= False
            self.next_button.disabled = False
        
    @discord.ui.button(label="|<",style=discord.ButtonStyle.primary)
    async def first_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        self.pg = 1
        until_item = self.pg * self.maximum
        from_item = until_item - self.maximum
        await self.update_message(self.data[:until_item])
        
    @discord.ui.button(label="<",style=discord.ButtonStyle.primary)
    async def prev_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        self.pg -= 1
        until_item = self.pg * self.maximum
        from_item = until_item - self.maximum
        await self.update_message(self.data[from_item:until_item])
        
    @discord.ui.button(label='>',style=discord.ButtonStyle.primary)
    async def next_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        self.pg += 1
        until_item = self.pg * self.maximum
        from_item = until_item - self.maximum
        await self.update_message(self.data[from_item:until_item])
        
    @discord.ui.button(label='>|',style=discord.ButtonStyle.primary)
    async def last_page_button(self, interaction:discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        self.pg = int(len(self.data)/self.maximum) + 1
        until_item = self.pg * self.maximum
        from_item = until_item - self.maximum
        await self.update_message(self.data[from_item:])
        
        
        
        
        
class Music(commands.Cog):
    """Play Music in voice channels!"""
    def __init__(self, client: commands.Bot):
        self.client = client
        self.currentSong = currentSong
        self.queues = defaultdict(list)
        self.queue_lock = asyncio.Lock()
        
    def is_connected(self, ctx: commands.Context) -> bool:
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        return vc_client and vc_client.is_connected()
        
    async def search_yt(self,searchquery,YDL_OPTIONS):
        results = []
        try:
            with YoutubeDL(YDL_OPTIONS) as ydl:
                info = ydl.extract_info(f"ytsearch:{searchquery}", download=False)
                if 'entries' in info and info['entries']:
                    results.append(info['entries'][0])
        except Exception as e:
            logging.error(f"Error during batch search: {e}")
        return results
        
    async def first_song(self,ctx:commands.Context,vc_client:discord.VoiceClient,FFMPEG_OPTIONS):
        guild_id = str(ctx.guild.id)
        print("Going to the async lock :D")
        async with self.queue_lock:
            if guild_id in self.queues and self.queues[guild_id]:
                print("Queue is not empty, preparing to play the first song...")
                info = self.queues[guild_id].pop(0)
                print(f"Song info: {info}")
                URL = info['url']
                try:
                    if vc_client.is_connected():
                        print(f"Playing song from URL: {URL}")
                        vc_client.play(
                            FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS)
                            ,after=lambda e: asyncio.run_coroutine_threadsafe(
                                self.after_song(ctx, vc_client, FFMPEG_OPTIONS), self.client.loop
                            )
                        )
                        self.currentSong = info
                        embed=discord.Embed(
                            title=f"<:cdplay:1317455270913507348> **Now Playing:** {info.get('title', None)}",
                            url=str(info.get('webpage_url', None)),
                            description=f"Played by: {ctx.author.name.replace("#0", "")}",
                            color=discord.Color.from_rgb(38, 40, 43)
                        )
                        await ctx.send(embed=embed)
                    else:
                        await ctx.send(embed=discord.Embed(
                            description=":x: Not connect to Voice Channel!",
                            color=discord.Color.red()
                        ))
                except Exception as e:
                    print(f"ERROR FOUND! {e}")
                    logging.error(traceback.format_exc())
                    await self.after_song(ctx, vc_client, FFMPEG_OPTIONS)
                
    async def load_playlist(self,ctx:commands.Context,spotify:spotipy.Spotify,link,FFMPEG_OPTIONS,YDL_OPTIONS1, vc_client: discord.VoiceClient):
        try:
            guild_id = str(ctx.guild.id)
            playlist = spotify.playlist_items(link)
            tracks = playlist['items']
            await ctx.send(embed=discord.Embed(
                    title=f"Added **{len(tracks)}** Songs from the playlist.",
                    color=discord.Color.green()
            ))
            if guild_id not in self.queues:
                self.queues[guild_id] = []
                
            for batch in range(0, len(tracks), 10):  # Process in batches of 10
                for i,item in enumerate(tracks[batch:batch+10]):
                    track = item['track']
                    search_query = f"{track['name']} {', '.join(track['artist']['name'] for track['artist'] in track['artists'])} Audio"
                    with YoutubeDL(YDL_OPTIONS1) as ydl:
                        result = ydl.extract_info(f"ytsearch:{search_query}", download=False)
                        if 'entries' in result and len(result['entries']) > 0:
                            info = result['entries'][0]
                            info['playedBy'] = ctx.author.name.replace('#0', '')  # Custom metadata for the track
                            self.queues[guild_id].append(info)
                            if i==0 and not vc_client.is_playing():
                                await self.first_song(ctx, vc_client, FFMPEG_OPTIONS)
        except Exception as e:
            logging.error(f"error: {traceback.format_exc()}")
            
    async def load_album(self,ctx:commands.Context,spotify:spotipy.Spotify,link,FFMPEG_OPTIONS,YDL_OPTIONS1, vc_client:discord.VoiceClient):
        guild_id = str(ctx.guild.id)
        async with self.queue_lock:
        
            album = spotify.album_tracks(link)
            tracks = album['items']
            
            await ctx.send(embed=discord.Embed(
                    title=f"Added **{len(tracks)}** Songs from the album.",
                    color=discord.Color.green()
            ))
            
            if guild_id not in self.queues:
                self.queues[guild_id] = []
                
            try:
                first_track = tracks.pop(0)
                search_query = f"{first_track['name']} {', '.join(first_track['artist']['name'] for first_track['artist'] in first_track['artists'])} Audio"
                with YoutubeDL(YDL_OPTIONS1) as ydl:
                    result = ydl.extract_info(f"ytsearch:{search_query}", download=False)
                    if 'entries' in result and len(result['entries']) > 0:
                        info = result['entries'][0]
                        info['playedBy'] = ctx.author.name.replace('#0', '')
                        self.queues[guild_id].append(info)
                        await self.first_song(ctx,vc_client,FFMPEG_OPTIONS)
            except Exception as e:
                logging.error(f"ERROR FOUND!: {traceback.format_exc()}")
                
            for batch in range(0, len(tracks), 10):    
                for i,track in enumerate(tracks[batch:batch+10]):
                    search_query = f"{track['name']} {', '.join(track['artist']['name'] for track['artist'] in track['artists'])} Audio"
                    try:
                        with YoutubeDL(YDL_OPTIONS1) as ydl:
                            result = ydl.extract_info(f"ytsearch:{search_query}", download=False)
                            if 'entries' in result and len(result['entries']) > 0:
                                info = result['entries'][0]
                                info['playedBy'] = ctx.author.name.replace('#0', '')
                                self.queues[guild_id].append(info)
                                print(f"Is VC playing? {vc_client.is_playing()}")
                                if i==0 and not vc_client.is_playing() and vc_client.is_connected():
                                    print("Playing first song")
                                    await self.first_song(ctx,vc_client,FFMPEG_OPTIONS)  # CAUSING PROBLEMS??
                    except Exception as e:
                        logging.error(f"Error loading track '{track['name']}': {e}")
                        await ctx.send(embed=discord.Embed(
                            title=f":x: Could not add '{track['name']}' to the queue. Skipping...",
                            color=discord.Color.red()
                        ))
                    
                
        
    async def after_song(self, ctx:commands.Context, vc_client, FFMPEG_OPTIONS):
        guild_id = str(ctx.guild.id)
        async with self.queue_lock:
            if guild_id in self.queues and self.queues[guild_id]:
                info = self.queues[guild_id].pop(0)
                URL = info['url']
                try:
                    vc_client.play(
                        FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS),
                        after=lambda e: asyncio.run_coroutine_threadsafe(
                            self.after_song(ctx, vc_client, FFMPEG_OPTIONS), self.client.loop
                        ).result()
                    )
                    self.currentSong = info
                    embed=discord.Embed(
                        title=f"<:cdplay:1317455270913507348> **Now Playing:** {info.get('title', None)}",
                        url=str(info.get('webpage_url', None)),
                        description=f"Played by: {ctx.author.name.replace("#0", "")}",
                        color=discord.Color.from_rgb(38, 40, 43)
                    )
                    await ctx.send(embed=embed)
                    print(f"Now playing: {info.get('title')}")
                except Exception as e:
                    print(f"Error playing song: {e}")
                    await self.after_song(ctx, vc_client, FFMPEG_OPTIONS)
            else:
                print("Queue is empty...")
        
    @commands.command()
    async def join(self, ctx:discord.Message):
        """Joins a Voice Channel you are currently in"""
        try:
            if not discord.opus.is_loaded():
                discord.opus.load_opus(opus_path)
            voice_ch = ctx.author.voice.channel

            if voice_ch:
                await voice_ch.connect()
                await ctx.send(embed=discord.Embed(
                    title="**Joined VC!**",
                    description="**Use \"$play\" to play music!**",
                    color=discord.Colour.green()
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title="**You are not in a voice channel!**",
                    description="You need to join a voice channel for it to work!",
                    color=discord.Colour.red()
                ))
        except Exception as e:
            logging.error(f"error: {traceback.format_exc()}")

    @commands.command()
    async def play(self, ctx:commands.Context,*, link:str):
        """Play music from source or search using keywords (supports spotify and youtube)"""
        try:
            guild_id = str(ctx.guild.id)
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            vc_ch = ctx.author.voice.channel
            if guild_id not in self.queues:
                self.queues[guild_id] = []
                
            if not discord.opus.is_loaded():
                discord.opus.load_opus(opus_path)
                
            if not vc_client or not self.is_connected(ctx):
                vc_client = await vc_ch.connect()
                
            async with self.queue_lock:
                
                if vc_client is None:
                    await ctx.send(embed=discord.Embed(
                        title=":x: Unable to join voice channel!",
                        description="Please try again or check bot permissions.",
                        color=discord.Color.red()
                    ))
                    return
                    
                FFMPEG_OPTIONS = {
                    'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                    'options': '-vn',
                }
                YDL_OPTIONS1 = {
                    'format': 'bestaudio[filesize<50M]/bestaudio/best',
                    'noplaylist': False,
                    'concurrent-fragments': 16,
                    'extractaudio': True,
                    'keepvideo': False,
                    'geo_bypass': True,
                    'throttled-rate': None,
                    'socket_timeout': 5,
                    'source_address': '0.0.0.0',
                }

                YDL_OPTIONS2 = {
                    'format': 'bestaudio[filesize<50M]/bestaudio/best',
                    'noplaylist': True,
                    'concurrent-fragments': 16,
                    'extractaudio': True,
                    'audioformat': 'mp3',
                    'nocheckcertificate': True,
                    'keepvideo': False,
                    'geo_bypass': True,
                    'throttled-rate': None,
                    'socket_timeout': 5,
                    'source_address': '0.0.0.0',
                }

                
                if "https://open.spotify.com" in link:
                    client_id = "ef70920026c2446589b90a2e49338da4"
                    client_secret = "0eec6db72a32406c8372a2e1d6bbf455"
                    spotify = spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=client_id,client_secret=client_secret))
                    if "track" in link:
                        song = spotify.track(link)
                        if not song:
                            await ctx.send(embed=discord.Embed(
                                    title=":x: No results found!",
                                    description=f"Could not find any results for '{link}'.",
                                    color=discord.Color.red()
                            ))
                            return
                        search_query = f"{song['name']} {', '.join(song['artist']['name'] for song['artist'] in song['artists'])} Audio"
                        with YoutubeDL(YDL_OPTIONS1) as ydl:
                            info = ydl.extract_info(f"ytsearch:{search_query}", download=False)['entries'][0]
                            URL = info['url']
                        if not vc_client.is_playing():
                            print(URL)
                            self.currentSong = info
                            vc_client.play(
                                FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS)
                                ,after=lambda e: self.client.loop.create_task(self.after_song(ctx, vc_client, FFMPEG_OPTIONS)
                            ))
                            embed = discord.Embed(
                                title=f"Now Playing: {song['name']}",
                                url=link,
                                description=f"Played by: {ctx.author.name.replace("#0", "")}",
                                color=discord.Color.from_rgb(38, 40, 43)
                            )
                            print(song['album']['images'][0]['url'])
                            embed.set_thumbnail(url=song['album']['images'][0]['url'])
                            await ctx.send(embed=embed)
                            return
                        else:
                            info['playedBy'] = ctx.author.name.replace('#0', '')
                            self.queues[guild_id].append(info)
                            embed=discord.Embed(
                                title=f"Added {song['name']} to the Queue.",
                                color=discord.Color.from_rgb(38, 40, 43)
                            )
                            embed.set_thumbnail(url=song['album']['images'][0]['url'])
                            await ctx.send(embed=embed)
                            return
                        
                    elif "playlist" in link:
                        playlist_id = link.split("playlist/")[1].split("?")[0]
                        print(f"Extracted playlist_id: {playlist_id}")
                        asyncio.create_task(self.load_playlist(ctx,spotify,playlist_id,FFMPEG_OPTIONS,YDL_OPTIONS1,vc_client))
                        return
                    elif "album" in link:
                        album_id = link.split("album/")[1].split("?")[0]
                        asyncio.create_task(self.load_album(ctx,spotify,album_id,FFMPEG_OPTIONS,YDL_OPTIONS1,vc_client))
                                
                        if not vc_client.is_playing():
                            self.currentSong = self.queues[guild_id]#[0]
                            await self.after_song(ctx, vc_client, FFMPEG_OPTIONS)
                        return
                with YoutubeDL(YDL_OPTIONS2) as ydl:
                    if "youtube.com/watch?v=" in link or "youtu.be/" in link or "https://www.youtube.com/shorts" in link:
                        info = ydl.extract_info(link, download=False)
                    else:
                        search_results = await self.search_yt(link, YDL_OPTIONS2)
                        if search_results and len(search_results) > 0:
                            info = search_results[0]
                        else:
                            await ctx.send(embed=discord.Embed(
                                title=":x: No results found!",
                                description=f"Could not find any results for '{link}'.",
                                color=discord.Color.red()
                            ))
                            return
                if not vc_client.is_playing():
                    
                    URL = info['url']
                    self.currentSong = info
                    vc_client.play(
                        FFmpegPCMAudio(URL, executable="/Users/shivanshverma/audio-orchestrator-ffmpeg/bin/ffmpeg", **FFMPEG_OPTIONS)
                        ,after=lambda e: self.client.loop.create_task(self.after_song(ctx, vc_client, FFMPEG_OPTIONS)
                    ))
                    vc_client.is_playing()
                    embed=discord.Embed(
                        title=f"<:cdplay:1317455270913507348> **Now Playing:** {info.get('title', None)}",
                        url=str(info.get('webpage_url', None)),
                        description=f"Played by: {ctx.author.name.replace("#0", "")}",
                        color=discord.Color.from_rgb(38, 40, 43)
                    )
                    embed.set_thumbnail(url=info['thumbnail'])
                    await ctx.send(embed=embed)
                else:
                    info['playedBy'] = ctx.author.name.replace('#0', '')
                    self.queues[guild_id].append(info)
                    embed=discord.Embed(
                        title=f"Added {info.get('title', None)} to the Queue.",
                        color=discord.Color.from_rgb(38, 40, 43)
                    )
                    embed.set_thumbnail(url=info.get('thumbnail', None))
                    await ctx.send(embed=embed)
                    return
            
        except Exception as e:
            print("ERROR FOUND!:", traceback.format_exc())
            
    @commands.command()
    async def stop(self, ctx:commands.Context):
        """Stop all songs playing"""
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        
        if vc_client.is_playing():
            self.queues[str(ctx.guild.id)].clear()
            self.currentSong = None
            vc_client.stop()
            await ctx.send(embed=discord.Embed(
                title="Stopping Music!",
                description="**Use \"?play (url)\" to play music!**",
                color=discord.Color.from_rgb(38, 40, 43)
            ))
        else:
            await ctx.send(embed=discord.Embed(
                title=":x: No song playing!",
                description="**Use \"?play (url)\" to play music!**",
                color=discord.Color.red()
            ))
            
    @commands.command()
    async def skip(self,ctx:commands.Context):
        """Skips the current music"""
        try:
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            
            if vc_client.is_playing():
                vc_client.stop()
                await ctx.send(embed=discord.Embed(
                    description="Skipping current music",
                    color=discord.Color.from_rgb(38, 40, 43)
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title=":x: No song playing!",
                    description="**Use \"$play (url/search term)\" to play music!**",
                    color=discord.Color.red()
                ))
        except Exception as e:
            logging.error(f"error: {traceback.format_exc()}")
            
    @commands.command()
    async def pause(self, ctx:commands.Context):
        """Pauses the current music"""
        try:
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            
            if vc_client.is_playing():
                vc_client.pause()
                await ctx.send(embed=discord.Embed(
                    description="Skipping current music",
                    color=discord.Color.from_rgb(38, 40, 43)
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title=":x: No song playing!",
                    description="**Use \"$play (url/search term)\" to play music!**",
                    color=discord.Color.red()
                ))
        except Exception as e:
            logging.error(f"error: {traceback.format_exc()}")
            
    @commands.command()
    async def unpause(self, ctx:commands.Context):
        """Unpauses the current music"""
        try:
            vc_client = get(self.client.voice_clients, guild=ctx.guild)
            
            if not vc_client.is_playing():
                vc_client.resume()
                await ctx.send(embed=discord.Embed(
                    description="Pausing current music",
                    color=discord.Color.from_rgb(38, 40, 43)
                ))
            else:
                await ctx.send(embed=discord.Embed(
                    title=":x: No song playing or paused!",
                    description="**Use \"$play (url/search term)\" to play music!**",
                    color=discord.Color.red()
                ))
        except Exception as e:
            logging.error(f"error: {traceback.format_exc()}")
            
    @commands.command()
    async def queue(self, ctx:commands.Context):
        """View music queue"""
        guild_id = str(ctx.guild.id)
        '''
        async with self.queue_lock:
            data = self.queues.get(guild_id, []) 
            if not data and not self.currentSong:
                await ctx.send("The queue is currently empty.")
                return
            
            pagination_view = PaginationView(data=data,current_song=self.currentSong)
            pagination_view.data = data
            await pagination_view.send(ctx)
        
        '''
        embed=discord.Embed(
            title="Current Queue:",
            color=discord.Color.green()
        )
        
        embed.add_field(
            name="__Currently Playing:__",
            value=f"- [{self.currentSong['title']}]({self.currentSong['webpage_url']})" if self.currentSong else "None",
            inline=False
        )
        
        embed.add_field(
            name="__Queue:__",
            value="",
            inline=False
        )
        if guild_id in self.queues and (self.currentSong is not None or len(self.queues[guild_id]) >0):
            for i,info in enumerate(self.queues[guild_id], start=1):
                try:
                    embed.add_field(name="",value=f"({i}). [{info.get('title', 'Unknown Title')}]({info['webpage_url']}) By {info['uploader']}", inline=False)
                except Exception as e:
                    embed.add_field(name=f"({i}). **Unknown Title**", value="Details missing.", inline=False) 
            await ctx.send(embed=embed)
        else:
            await ctx.send("Queue is Empty! Use the ?play command to add songs to the queue!")
        
        
            
    @commands.command()
    async def disconnect(self,ctx:commands.Context):
        """Disconnect from a Voice channel"""
        vc_client = get(self.client.voice_clients, guild=ctx.guild)
        vc_client.stop()
        await vc_client.disconnect()
            
            
async def setup(bot):
    await bot.add_cog(Music(bot))