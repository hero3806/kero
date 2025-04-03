from collections import defaultdict, deque
import datetime
import json
import os
import random
import re
import aiohttp
import discord
from discord.ext import commands
import praw
import requests

wchannel = None

class Fun(commands.Cog):
    """Some Goofy commands that do ABSOLUTELY NOTHING!"""
    def __init__(self, client: commands.Bot):
        self.client = client
        self.msgdel = deque(maxlen=4)
        self.edited_messages = defaultdict(list)
        self.redditAPI = praw.Reddit(
            client_id="I3ffB1_Ptra_a1xNms6Iug",
            client_secret="62zJFUaYCJObRgkku1Ovp-Tt2OgOaw",
            user_agent="keroREAL"
        )
        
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
            response = requests.get(url, timeout=5).json()

            if "message" in response:
                return "Meme Not Found", None, "Error fetching meme: " + response["message"]    

            title = response.get("title", "Unknown Meme")
            image_url = response.get("url")
            description = response.get("selftext", "")

            return title, image_url, description
        except Exception as e:
            print(f"Error fetching meme: {e}")
            return "Meme Not Found", None, "Error fetching meme"
        
    @commands.Cog.listener()
    async def on_message_delete(self, message:discord.Message):
        if message.author.bot: return
        self.msgdel.append(message)

    @commands.Cog.listener()
    async def on_message_edit(self, before:discord.Message, after:discord.Message):
        if before.author.bot or before.content == after.content: return
        self.edited_messages[before.id].append(before.content)
        
        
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
    async def leave(self, ctx:commands.Context):
        leave_server = self.client.get_guild(1290743571023925279)
        await leave_server.leave()
        await ctx.send(f"Left {leave_server.name}")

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
        """doesnt work lol"""
        if not self.msgdel:
            await ctx.send(embed=discord.Embed(
                description=":x: No deleted messages!",
                color=discord.Color.red()
            ))
            return
        embeds = []
        for message in self.msgdel:
            guild = message.guild
            guild_id = str(guild.id)
            
            file=f"serverSetting/{guild_id}({guild.name})/chatrevival.json"
            channel = self.load_json(file)
            
            if message.channel.id == channel.get(guild_id): return
            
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

    @commands.is_owner()
    @commands.command()
    async def say(self, ctx:commands.Context,*, msg):
        """(personal favourite) make the bot say something"""
        await ctx.message.delete()
        await ctx.send(msg)
        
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
                embed.set_image(url=image_url)  # ✅ Show image if available
            elif description:  
                embed.description = description[:4096]  # ✅ Show text if no image
            else:  
                embed.description = "No image or description available."

            embed.set_footer(text=f"From r/{subreddit}")  # ✅ Fixed footer

            await ctx.send(embed=embed)
        except Exception as e:
            print(f"Error in /reddit command: {e}")
            await ctx.send("An error occurred while fetching the meme.")
        
            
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
    async def rape(self, ctx:commands.Context, user:discord.User):
        """i misspelt \"rap\" i swear please dont arrest me-"""
        embed = discord.Embed(
            color=discord.Colour.from_rgb(54, 57, 63)
        )
        
        gif = random.choice(["https://media1.tenor.com/m/JH5ELZvMg6gAAAAd/sex-erotic.gif", "https://media1.tenor.com/m/Zu93Ln0TiZMAAAAd/dudu-massage-bubu-ass-oh-yeah-baby.gif"])
        embed.set_image(url=gif)
        
        await ctx.send(f"*** :eggplant: OH NO! __{user.display_name}__ has been RAPED!***", embed=embed)
        
    @commands.command()
    async def knife(self,ctx:commands.Context,user:discord.Member):
        """Sends the amount of knife eaten"""
        perc = random.randint(0,10000)
        embed = discord.Embed(
            title="knife eaten r8 machine",
            description=f"{user.name.replace('#0', '')} has eaten {str(perc)} metal knives.",
            color=discord.Colour.from_rgb(54, 57, 63)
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
        
    @commands.command()
    async def delchannel(self,ctx:commands.Context,channel, reason):
        """idek why this is here (fake deletes a channel)"""
        embed=discord.Embed(
            title=f":white_check_mark: Succesfully Removed the Channel {channel}",
            description=f"`Reason:` {str(reason)}",
            color=discord.Colour.green()
        )
        await ctx.send(embed=embed)
        
    @commands.command()
    async def kill(self, ctx:commands.Context, user:discord.User):
        """KILL SOMEONE (for legal reasons this is a joke)"""
        embed = discord.Embed(
            color=discord.Colour.from_rgb(54, 57, 63)
        )
        
        gif= random.choice(["https://media1.tenor.com/m/b7UhYIWfmXEAAAAd/yumeko-mirai-nikki.gif", "https://media1.tenor.com/m/jrnH6CdNne0AAAAd/2s.gif"])
        
        embed.set_image(url=gif)
        
        await ctx.send(content=f"🔪**| {user.mention}*, you just got VIOLENTLY MURDERED by* {ctx.author.mention}**", embed=embed)
        
            
async def setup(bot):
    await bot.add_cog(Fun(bot))