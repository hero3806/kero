import datetime
import os
import traceback
import discord
from discord.ext import commands
from discord import FFmpegOpusAudio
import lavalink
from lavalink.errors import ClientError
from lavalink.events import TrackStartEvent
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

class ControllerView(discord.ui.View):
    def __init__(self, *, timeout = 800, player: lavalink.DefaultPlayer):
        super().__init__(timeout=timeout)
        self.player = player
        
    @discord.ui.button(style=discord.ButtonStyle.danger, label="Stop")
    async def stop_button(self, inter:discord.Interaction, button: discord.ui.Button):
        try:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            
            if self.player:
                await inter.response.defer()
                await self.player.stop()
                self.player.queue.clear()
                await inter.followup.send(f"🛑 Stopped all music!\n`Requested By: {inter.user.display_name}`")
                return
            
            await inter.followup.send("Something went wrong.")
        except Exception as e:
            print(e)
            if not inter.response.is_done():
                await inter.response.send_message("An error occurred.", ephemeral=True)
                
    @discord.ui.button(style=discord.ButtonStyle.green, label="Skip ⏭️")
    async def skip_button(self, inter:discord.Interaction, button: discord.ui.Button):
        try:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            if self.player:
                await inter.response.defer()
                await self.player.skip()
                await inter.followup.send(f"Skipped to `{self.player.current.title}`!\n\n`Requested By: {inter.user.display_name}`")
                return
            
            await inter.followup.send("Something went wrong.")
        except Exception as e:
            print(e)
            if not inter.response.is_done():
                await inter.response.send_message("An error occurred.", ephemeral=True)
            
    @discord.ui.button(style=discord.ButtonStyle.green, label="Loop Track 🔄")
    async def loop_song_button(self, inter:discord.Interaction, button: discord.ui.Button):
        try:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            if self.player:
                await inter.response.defer()
                self.player.set_loop(loop=1)

                # Create Turn Off Loop button
                off_loop_button = discord.ui.Button(style=discord.ButtonStyle.red, label="Turn Off Loop 🔁")

                async def disable_loop(interaction: discord.Interaction):
                    try:
                        off_loop_button.disabled = True
                        self.player.set_loop(loop=0)
                        await interaction.response.send_message(
                            f"🔁 Loop mode turned off!\n\n`Requested By: {interaction.user.display_name}`",
                            ephemeral=True
                        )
                    except Exception as e:
                        print("[Loop Off ERROR]:", e)
                        if not interaction.response.is_done():
                            await interaction.response.send_message("An error occurred.", ephemeral=True)

                off_loop_button.callback = disable_loop
                dynamic_view = discord.ui.View(timeout=30)
                dynamic_view.add_item(off_loop_button)
                await inter.followup.send(f"Looping Current Song: `{self.player.current.title}`!\n\n`Requested By: {inter.user.display_name}`", view=dynamic_view)
                return
            
            await inter.followup.send("Something went wrong.")
        except Exception as e:
            print(e)
            if not inter.response.is_done():
                await inter.response.send_message("An error occurred.", ephemeral=True)
                
    @discord.ui.button(style=discord.ButtonStyle.green, label="Loop Queue 🔄")
    async def loop_queue_button(self, inter:discord.Interaction, button: discord.ui.Button):
        try:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            if self.player:
                await inter.response.defer()
                self.player.set_loop(loop=2)
                
                # Create Turn Off Loop button
                off_loop_button = discord.ui.Button(style=discord.ButtonStyle.red, label="Turn Off Loop 🔁")

                async def disable_loop(interaction: discord.Interaction):
                    try:
                        off_loop_button.disabled = True
                        self.player.set_loop(loop=0)
                        await interaction.response.send_message(
                            f"🔁 Loop mode turned off!\n\n`Requested By: {interaction.user.display_name}`",
                            ephemeral=True
                        )
                    except Exception as e:
                        print("[Loop Off ERROR]:", e)
                        if not interaction.response.is_done():
                            await interaction.response.send_message("An error occurred.", ephemeral=True)

                off_loop_button.callback = disable_loop
                dynamic_view = discord.ui.View(timeout=30)
                dynamic_view.add_item(off_loop_button)
                await inter.followup.send(f"🚶‍♂️‍➡️🚶‍♂️‍➡️Looping Current Queue!\n\n`Requested By: {inter.user.display_name}`", view=dynamic_view)
                return
            
            await inter.followup.send("Something went wrong.")
        except Exception as e:
            print(e)
            if not inter.response.is_done():
                await inter.response.send_message("An error occurred.", ephemeral=True)
            
    @discord.ui.button(style=discord.ButtonStyle.grey, label="Pause ⏸️")
    async def pause_button(self, inter:discord.Interaction, button: discord.ui.Button):
        if self.player:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            await inter.response.defer()
            await self.player.set_pause(pause=True)
            
            unpause_button = discord.ui.Button(style=discord.ButtonStyle.red, label="Turn Off Loop 🔁")
            async def unpause(interaction: discord.Interaction):
                    try:
                        unpause_button.disabled = True
                        await self.player.set_pause(pause=False)
                        await interaction.response.send_message(
                            f"▶️ Unpaused!\n\n`Requested By: {interaction.user.display_name}`",
                            ephemeral=True
                        )
                    except Exception as e:
                        print("[Unpause ERROR]:", e)
                        if not interaction.response.is_done():
                            await interaction.response.send_message("An error occurred.", ephemeral=True)

            unpause_button.callback = unpause
            dynamic_view = discord.ui.View(timeout=30)
            dynamic_view.add_item(unpause_button)
            
            await inter.followup.send(f"Pausing Current Song: `{self.player.current.title}`!\n\n`Requested By: {inter.user.display_name}`", view=dynamic_view)
            return
        
        await inter.followup.send("Something went wrong.")
        
    @discord.ui.button(style=discord.ButtonStyle.green, label="Start Over")
    async def start_over(self, inter:discord.Interaction, button: discord.ui.Button):
        print(f"[DEBUG] Start Over clicked by {inter.user}")
        try:
            if not inter.user.voice.channel:
                return await inter.response.send_message("You are not in a voice channel!", ephemeral=True)
            if self.player:
                await inter.response.defer()
                self.player.play(self.player.current)
                await inter.followup.send(f"Starting Over Current Song: `{self.player.current.title}`!\n\n`Requested By: {inter.user.display_name}`")
                return
            
            await inter.followup.send("Something went wrong.")
        except Exception as e:
            print("[Start Over ERROR]:", e)
            if not inter.response.is_done():
                await inter.response.send_message("An error occurred.", ephemeral=True)
                
class LavalinkVoiceClient(discord.VoiceProtocol):
    """
    This is the preferred way to handle external voice sending
    This client will be created via a cls in the connect method of the channel
    see the following documentation:
    https://discordpy.readthedocs.io/en/latest/api.html#voiceprotocol
    """

    def __init__(self, client: discord.Client, channel: discord.abc.Connectable):
        self.client = client
        self.channel = channel
        self.guild_id = channel.guild.id
        self._destroyed = False

        # Create a shortcut to the Lavalink client here.
        self.lavalink = self.client.music

    async def on_voice_server_update(self, data):
        # the data needs to be transformed before being handed down to
        # voice_update_handler
        lavalink_data = {
            't': 'VOICE_SERVER_UPDATE',
            'd': data
        }
        await self.lavalink.voice_update_handler(lavalink_data)

    async def on_voice_state_update(self, data):
        channel_id = data['channel_id']

        if not channel_id:
            # Clear queue if bot is kicked or disconnected
            await self._destroy()
            if self.channel.guild.id in self.client.cogs['Music'].queue:
                self.client.cogs['Music'].queue[self.channel.guild.id].clear()
            return

        self.channel = self.client.get_channel(int(channel_id))

        # the data needs to be transformed before being handed down to
        # voice_update_handler
        lavalink_data = {
            't': 'VOICE_STATE_UPDATE',
            'd': data
        }

        await self.lavalink.voice_update_handler(lavalink_data)

    async def connect(self, *, timeout: float, reconnect: bool, self_deaf: bool = False, self_mute: bool = False) -> None:
        """
        Connect the bot to the voice channel and create a player_manager
        if it doesn't exist yet.
        """
        # ensure there is a player_manager when creating a new voice_client
        self.lavalink.player_manager.create(guild_id=self.channel.guild.id)
        await self.channel.guild.change_voice_state(channel=self.channel, self_mute=self_mute, self_deaf=self_deaf)

    async def disconnect(self, *, force: bool = False) -> None:
        """
        Handles the disconnect.
        Cleans up running player and leaves the voice client.
        """
        player = self.lavalink.player_manager.get(self.channel.guild.id)

        # no need to disconnect if we are not connected
        if not force and not player.is_connected:
            return

        # None means disconnect
        await self.channel.guild.change_voice_state(channel=None)

        # update the channel_id of the player to None
        # this must be done because the on_voice_state_update that would set channel_id
        # to None doesn't get dispatched after the disconnect
        player.channel_id = None
        await self._destroy()

    async def _destroy(self):
        self.cleanup()

        if self._destroyed:
            # Idempotency handling, if `disconnect()` is called, the changed voice state
            # could cause this to run a second time.
            return

        self._destroyed = True

        try:
            await self.lavalink.player_manager.destroy(self.guild_id)
        except ClientError:
            pass
        
class Music(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        self.lavalink_initialized = False
    
    def format_duration(self, duration_ms):
        seconds = int(duration_ms / 1000)
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        if hours:
            return f"{hours}:{minutes:02}:{seconds:02}"
        return f"{minutes}:{seconds:02}"
    
    def _build_spotify_query(self, song: dict):
        return f"{song['name']} {', '.join(artist['name'] for artist in song['artists'])} Audio"
    
    def get_term(self, query:str):
        try:
            if any(domain in query for domain in [
                "youtube.com/watch?v=",
                "youtu.be/",
                "www.youtube.com/shorts",
                "youtube.com/playlist",
                "music.youtube.com/playlist"
            ]):
                if "music.youtube.com" in query:
                    query = query.replace("music.youtube.com", "www.youtube.com")
                return query
            
            # Use Spotify Client IF AND ONLY IF it's a spotify link
            
            if "https://open.spotify.com" in query:
                
                # Spotify Credentials
                client_id = os.getenv("CLIENT_ID")
                client_secret = os.getenv("CLIENT_SECRET")
                spotify = spotipy.Spotify(auth_manager=SpotifyClientCredentials(client_id=client_id,client_secret=client_secret))
                
                if "track" in query:
                    song = spotify.track(query)
                    # If error
                    if not song: 
                        return None
                    
                    term = self._build_spotify_query(song)
                    print("[DEBUG] Spotify Query:", term)
                    
                    return f"ytsearch:{term}"
                
                if "playlist" in query:
                    playlist = spotify.playlist_items(query)
                    if not playlist or not playlist.get("items"):
                        return None

                    # Convert all playlist tracks into search queries
                    tracks = []
                    for item in playlist["items"]:
                        track_data = item.get("track")
                        if not track_data:
                            continue
                        track_query = self._build_spotify_query(track_data)
                        tracks.append(f"ytsearch:{track_query}")
                    
                    return tracks
                
                if "album" in query:
                    album_id = query.split("album/")[1].split("?")[0]
                    album = spotify.album_tracks(album_id)
                    
                    if not album or not album.get("items"):
                        return None
                    
                    tracks = []
                    for track_data in album["items"]:
                        track_query = self._build_spotify_query(track_data)
                        tracks.append(f"ytsearch:{track_query}")
                        
                    return tracks
                
                if "artist" in query:
                    artist_id = query.split("artist/")[1].split("?")[0]
                    artist = spotify.artist_top_tracks(artist_id)
                    
                    if not artist or not artist.get("tracks"):
                        return None
                    
                    tracks = []
                    for track_data in artist["tracks"]:
                        track_query = self._build_spotify_query(track_data)
                        tracks.append(f"ytsearch:{track_query}")
                    
                    return tracks

            # Fallback if none                
            return f"ytsearch:{query}"
        except Exception as e:
            print("[ERROR] get_term failed:", e)
            return None
        
    def get_queue_embed(self, track: lavalink.AudioTrack) -> discord.Embed:
        embed = discord.Embed(
            title="🚶‍♂️‍➡️🚶‍♂️‍➡️Added to the Queue",
            description=f"{track.title} - `{self.format_duration(track.duration)}`",
            color=discord.Colour.from_rgb(224, 200, 255)
        )
        embed.set_thumbnail(url=f"https://img.youtube.com/vi/{track.identifier}/hqdefault.jpg")
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        return embed
    
    def get_play_embed(self, track: lavalink.AudioTrack) -> discord.Embed:
        embed = discord.Embed(
            title=f"Now Playing: {track.title}",
            url=track.uri,
            description=f"By: {track.author}\n`{self.format_duration(track.duration)}`",
            color=discord.Colour.from_rgb(224, 200, 255)
        )
        embed.set_thumbnail(url=f"https://img.youtube.com/vi/{track.identifier}/hqdefault.jpg")
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        return embed
            
    @commands.Cog.listener()
    async def on_ready(self):
        await self.client.wait_until_ready()

        if not hasattr(self.client, "music"):
            self.client.music = lavalink.Client(self.client.user.id)
            """
            self.client.music.add_node(
                host=os.getenv("HOST"),
                port=1047,
                password=os.getenv("PASSWORD"),
                region='frankfurt',
                name="kero-node1",
                ssl=False
            )
            """
            self.client.music.add_node(
                host=os.getenv("HOST2"),
                port=80,
                password=os.getenv("PASSWORD2"),
                region='frankfurt',
                name="kero-node2",
                ssl=False
            )
            
            self.client.music.add_event_hook(self.track_start_event)
            
            print("Nodes:", self.client.music.nodes)
           
    
    def on_socket_response(self, data):
        if data.get("t") in ("VOICE_STATE_UPDATE", "VOICE_SERVER_UPDATE"):
            print("[Voice Sync]", data["t"])
        self.client.music.voice_update_handler(data)
        
    async def track_start_event(self, event):
        if not isinstance(event, TrackStartEvent):
            return
        
        guild = self.client.get_guild(int(event.player.guild_id))
        if not guild:
            return

        player = self.client.music.player_manager.get(event.player.guild_id)
        channel = guild.get_channel(player.ctx_channel)
        if not channel:
            return

        view = ControllerView(player=player)
        embed = self.get_play_embed(event.track)
        
        await channel.send(embed=embed, view=view)
            
    
    @commands.command(name="play", aliases=["p"])
    async def play(self, ctx:commands.Context,*, query:str= None):
        try:
            if not query and not ctx.message.attachments: return
            
            attachments = ctx.message.attachments

            for attachment in attachments:
                if attachment.content_type and (
                    attachment.content_type.startswith("video/") or 
                    attachment.content_type.startswith("audio/")
                ):
                    print("This is an attachment!")
                    if not ctx.voice_client:
                        vc_client = await ctx.author.voice.channel.connect()
                    
                    FFMPEG_OPTIONS = {
                        'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                        'options': '-vn',
                    }
                    
                    vc_client.play(
                        FFmpegOpusAudio(source=attachment.url, options=FFMPEG_OPTIONS)
                    )
                    return
                    
            player = self.client.music.player_manager.create(ctx.guild.id)

            if not ctx.voice_client:
                await ctx.author.voice.channel.connect(cls=LavalinkVoiceClient)

            player.channel_id = ctx.author.voice.channel.id
            player.ctx_channel = ctx.channel.id
            print("[DEBUG] Raw query:", query)
            term = self.get_term(query)
            print("[DEBUG] Processed term:", term)

            if isinstance(term, list):

                for search in term:
                    results = await self.client.music.get_tracks(search)
                    if not results or not results['tracks']:
                        continue
                    track_info = results['tracks'][0]
                    track = lavalink.AudioTrack(track_info, ctx.author.id)
                    player.add(requester=ctx.author.id, track=track)
                    
                    if not player.is_playing:
                        await player.play()
                        
                await ctx.send(f"✅ Added `{len(term)}` tracks from Spotify playlist to the queue.")
                return
            else:
                results = await self.client.music.get_tracks(term)

            if not results or not results['tracks']:
                return await ctx.send("No results found.")
            was_playing = player.is_playing
            
            if term.startswith("ytsearch:"):
                # For searches, only take the first result
                track_info = results['tracks'][0]
                track = lavalink.AudioTrack(track_info, ctx.author.id)
                player.add(requester=ctx.author.id, track=track)
            else:
                # For direct links (e.g. YouTube playlist), add all
                for track_info in results['tracks']:
                    track = lavalink.AudioTrack(track_info, ctx.author.id)
                    player.add(requester=ctx.author.id, track=track)

            if not was_playing:
                await player.play()
            else:
                embed = self.get_queue_embed(track)
                await ctx.send(embed=embed)
        except Exception as e:
            print(e)
            traceback.print_exc()
            
    @commands.command(name="stop", aliases=["s"])
    async def stop(self, ctx:commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if player:
            if not ctx.author.voice.channel:
                await ctx.send("You are not in a voice channel!")
                return
            
            await player.stop()
            player.queue.clear()
            await ctx.send("🛑 Stopped all music!")
        
    @commands.command(name="disconnect", aliases=["leave", "dc"])
    async def leave(self, ctx:commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if ctx.voice_client:
            await ctx.voice_client.disconnect()
        if player:
            await player.destroy()
            player.queue.clear()
        
    @commands.command()
    async def skip(self, ctx):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if player and player.is_playing:
            await player.skip()
            
    @commands.command(name="queue", aliases=["q"])
    async def queues(self, ctx: commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if not player.queue and not player.current:
            return await ctx.send("Queue is empty!")

        current = player.current
        description = ""
        if current:
            description += f"### ▶️ Now Playing: {current['title']} - `{self.format_duration(current['duration'])}`\n"
            
        embed = discord.Embed(
            title="Song Queue",
            description=f"Want to play more songs? Use `$play <query>` or `$p <query>` to play more music! <:silly:1352921704376045638>{f"\n{description}" if description else ""}",
            color=discord.Colour.from_rgb(224, 200, 255)
        )

        description = ""
        if player.queue:
            for index, track in enumerate(player.queue, start=1):
                description += f"`{index}.` {track['title']} - `{self.format_duration(track['duration'])}`\n"

        embed.add_field(name="Song List:", value=description[:1024])
        await ctx.send(embed=embed)
        
    @commands.command(name="pause")
    async def pause(self, ctx:commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if not player.current:
            return await ctx.send("Play a song to Pause!")
        
        await player.set_pause(pause=True)
        
        await ctx.send("Paused the current song")
        
    @commands.command(name="unpause")
    async def unpause(self, ctx:commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if not player.current:
            return await ctx.send("Play a song to Unpause!")
        
        await player.set_pause(pause=False)
        
        await ctx.send("Unpaused the current song")
        
    @commands.command(name="loop", aliases=['l'])
    async def loop(self, ctx:commands.Context, mode:str):
        player = self.client.music.player_manager.get(ctx.guild.id)
        
        if not player.current:
            return await ctx.send("Play a song to loop!")
        
        if mode == "song":
            player.set_loop(loop=1)
            await ctx.send(f"Looping Current Song: {player.current.title}")
            
        elif mode == "queue" or mode == "q":
            player.set_loop(loop=2)
            await ctx.send(f"🚶‍♂️‍➡️🚶‍♂️‍➡️Looping Entire Queue")
        
        else:
            player.set_loop(loop=1)
            await ctx.send(f"Looping Current Song: **{player.current.title}**")
            
    @commands.command(name="startover")
    async def startover(self, ctx:commands.Context):
        player = self.client.music.player_manager.get(ctx.guild.id)
        if not player.current:
            return await ctx.send("Play a song to start over!")
        
        player.play(player.current)
        
        await ctx.send("🔃 Starting over Current Song!")
            
            
async def setup(bot:commands.Bot):
    await bot.add_cog(Music(bot))