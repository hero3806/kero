import asyncio
import base64
import os
import tempfile
import traceback
import discord
from discord.ext import commands
from discord.ext import tasks
from imports.jsonloaders import JSON
import instaloader

class ChannelSelect(discord.ui.ChannelSelect):
    def __init__(self):
        super().__init__(placeholder="Select Notification Channel")
        
    async def callback(self, inter: discord.Interaction):
        if inter.user.id != inter.message.author.id:
            await inter.response.send_message("You're not allowed to interact to this message")
            return
        
        file=f"serverSetting/{str(inter.guild.id)}/notifs.json"
        data = JSON.load_json(file)
        
        data["channel"] = self.values[0].id
        
        await inter.response.send_message(
            "<:tick:1352674451099095180> Notification Channel set!",
            ephemeral=True
        )
        
        await inter.message.delete()
        
class Notifs(commands.Cog):
    def __init__(self, client:discord.Client):
        self.client = client
        self.post.start()
        
    def instagram_user_exists(self, username: str) -> bool:
        try:
            loader = instaloader.Instaloader()
            instaloader.Profile.from_username(loader.context, username)
            return True
        except instaloader.ProfileNotExistsException:
            return False
        except Exception as e:
            print(f"Error checking user: {e}")
            return False
        
    async def load_instaloader_session(self) -> instaloader.Instaloader:
        insta = instaloader.Instaloader()

        session_b64 = os.getenv("IG_SESSION_B64")
        if session_b64:
            decoded = base64.b64decode(session_b64)
            with tempfile.NamedTemporaryFile(delete=False, suffix=".session") as tf:
                tf.write(decoded)
                tf.flush()
                session_file = tf.name
                insta.load_session_from_file("instagram", filename=session_file)
                return insta
        else:
            print("Instagram session not found in environment")
            return None
        
    async def get_post_id(self, username: str) -> str:
        insta = await self.load_instaloader_session()
        if not insta:
            return None
        
        profile = instaloader.Profile.from_username(insta.context, username)
        
        new_post = next(profile.get_posts())
        
        return new_post.shortcode
        
    async def get_post(self, username: str):
        insta = await self.load_instaloader_session()
        if not insta:
            return None
        profile = instaloader.Profile.from_username(insta.context, username)
        
        new_post = next(profile.get_posts())
        
        caption = new_post.caption
        post_url = f"https://www.instagram.com/p/{new_post.shortcode}/"
        timestamp = new_post.date_utc
        profile_picture = new_post.owner_profile.profile_pic_url
        
        if new_post.typename == "GraphImage":
            media_url = new_post.url
        elif new_post.typename == "GraphVideo":
            media_url = new_post.video_url 
        elif new_post.typename == "GraphSidecar":
            sidecar_nodes = new_post.get_sidecar_nodes()
            first_item = next(sidecar_nodes)
            media_url = first_item['display_url'] if not first_item['is_video'] else first_item['video_url']
        else:
            media_url = None
            
        return caption, post_url, timestamp, media_url, profile_picture
    
    @tasks.loop(seconds=30)
    async def post(self):
        await asyncio.sleep(1)
        base_path="serverSetting"
        
        for guild_id in os.listdir(base_path):
            if guild_id in ["Users", "1290743571023925279(Kingdom of Rishy's Basement)"]:
                continue
            
            file_path = f"{base_path}/{guild_id}/notifs.json"
            if not os.path.exists(file_path):
                continue  # Or create a default JSON file if needed

            data = JSON.load_json(file_path)
            
            if not data.get("channel") or not data.get("users"):
                continue
            
            insta = await self.load_instaloader_session()
            if not insta:
                continue  # skip this guild
            
            for username in data["users"]:
                try:
                    username = username.lower()
                    post_id = await self.get_post_id(username)
                    
                    if data["last_post"].get(username) != post_id:
                        caption, post_url, timestamp, media_url, pfp = await self.get_post(username)
                        
                        channel = self.client.get_channel(data["channel"])
                        
                        if not channel:
                            continue
                        
                        embed = discord.Embed(
                            title=f"{username} just uploaded!",
                            description = (caption or "") + f"\n:link: {post_url}",
                            color=discord.Colour.from_rgb(224, 200, 255)
                        )
                        
                        embed.set_author(name=username, icon_url=pfp)
                        embed.set_image(media_url)
                        embed.timestamp = timestamp
                        
                        await channel.send(embed=embed)
                        print(f"✅ Posted new update from @{username} in guild {guild_id}")
                        
                        if "last_post" not in data:
                            data["last_post"] = {}
                            
                        data["last_post"][username] = post_id
                        JSON.dump_json(data, f"{base_path}/{guild_id}/notifs.json")
                except Exception as e:
                    print("ERROR OCCURRED IN INSTAGRAM POST LOOP:\n", traceback.format_exc())
                    

    @commands.command()
    async def instagram(self, ctx:commands.Context, username: str):
        try:
            loading_emoji = "<a:loading:1353023297700368464>"
            
            await ctx.message.add_reaction(loading_emoji)
            
            username = username.lower()
            
            if not self.instagram_user_exists(username):
                embed = discord.Embed(
                    title="<:x1:1352897564625862656> Person doesn't exist",
                    description=f"`{username}` is either banned or not a real instagram account!",
                    color=discord.Color.red()
                )
                
                await ctx.send(embed=embed)
                return
            
            file = f"serverSetting/{str(ctx.guild.id)}/notifs.json"
            data = JSON.load_json(file=file) or {}

            data.setdefault("users", [])
            data.setdefault("last_post", {})

            if username not in data["users"]:
                data["users"].append(username)
            data["last_post"][username] = await self.get_post_id(username)

            JSON.dump_json(data, file)
            
            try:
                await ctx.message.remove_reaction(loading_emoji, ctx.me)  # safer way to remove bot's own reaction
            except discord.Forbidden:
                pass
            
            embed = discord.Embed(
                title="<:warning:1352674332928774144> Hold Up!",
                description=f"Set a channel for notifications for `{username}`! <:silly:1352921704376045638>",
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            
            view = discord.ui.View(timeout=None)
            view.add_item(ChannelSelect())
            
            
            await ctx.send(embed=embed, view=view)
        except Exception as e:
            print(e)
        
    
async def setup(bot: commands.Bot):
    await bot.add_cog(Notifs(bot))