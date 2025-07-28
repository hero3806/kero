from collections import defaultdict, deque
import datetime
import json
import os
import random
import re
import traceback
import re
import discord
from discord.ext import commands
import praw
import pandas as pd
from imports.jsonloaders import DBManager
     
    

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
        #self.wyr_df = pd.read_csv("resources/datasets/would-you-rather.csv")
        
    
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
    
    @commands.is_owner()
    @commands.command(name="wouldyourather", aliases=['wyd'])
    async def wyd(self, ctx:commands.Context):
        row = self.wyr_df.sample().iloc[0]

        option_1 = row['option_a']
        option_2 = row['option_b']
        votes1 = row['votes_a']
        votes2 = row['votes_b']

        total_votes = votes1 + votes2
        if total_votes > 0:
            pct1 = round((votes1 / total_votes) * 100, 1)
            pct2 = round((votes2 / total_votes) * 100, 1)
        else:
            pct1 = pct2 = 50.0

        embed = discord.Embed(
            title="Would You Rather...",
            description=f"1️⃣ {option_1}\n2️⃣ {option_2}",
            color=discord.Color.random()
        )
        
        embed.set_footer(text=f"Results: 1️⃣ {pct1}% | 2️⃣ {pct2}% ({total_votes} total votes)")

        await ctx.send(embed=embed)
        
    @commands.command()
    async def duck(self, ctx:commands.Context):
        await ctx.send("https://tenor.com/view/duck-sigma-duck-money-duck-duck-money-duck-sigma-gif-17190389745518007712")
        
async def setup(bot):
    await bot.add_cog(Fun(bot))