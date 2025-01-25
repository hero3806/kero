import datetime
import logging
import os
import traceback
import discord
from discord.ext import commands
import json

class Moderation(commands.Cog):
    """Moderation that is half-assed."""
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.Cog.listener()
    async def on_message(self,message:discord.Message):
        RB = 1290743571023925279
        LOG = 1308380007873118229
        if message.author.bot: return
        if message.guild.id == RB:
            channel = self.client.get_channel(LOG)
            sanitized_content = discord.utils.escape_mentions(message.content)
            await channel.send(f"**{message.author.name.replace('#0', '')}:** {sanitized_content}")
        
    @commands.Cog.listener()
    async def on_guild_join(self, guild:discord.Guild):
        path = f"serverSetting/{str(guild.id)}({guild.name})"
        try:
            os.makedirs(path)
            print("Making dir:" + path)
        except:
            with open('warns.json', 'f', encoding='utf8') as f:
                json.load(f)
            print("Dir exists! " + path)
            
    @commands.command()
    async def warnUser(self, ctx:commands.Context, user:discord.Member, reason):
        """Warn a user"""
        if ctx.author.id == 725371378517147668:
            await ctx.message.delete()
            file = f'serverSetting/{ctx.guild.id}/warns.json'
            os.makedirs(os.path.dirname(file), exist_ok=True)
            try:
                if os.path.exists(file):
                    with open(file, 'r', encoding='utf8') as f:
                        warns = json.load(f)
                else:
                    warns = {}
            except json.JSONDecodeError:
                warns = {}
                    
            if str(user.id) not in warns:
                warns[str(user.id)] = {"warns": 1}
                warns[str(user.id)]["warns"] = {warns[str(user.id)]["warns"]: reason}
            else:
                warns[str(user.id)]["warns"] += 1
                warns[str(user.id)]["warns"] = {warns[str(user.id)]["warns"]: reason}
                
            with open(file, 'w', encoding='utf8') as f:
                json.dump(warns, f, sort_keys=True, indent=4, ensure_ascii=False)
                
            
            embed=discord.Embed(
                title=f"<:moderation:1310219707017855066> **Warned User: {user.name.replace('#0', '')}**",
                color=discord.Colour.orange()
            )
            await ctx.send(embed=embed)
            await ctx.message.delete()
            
    @commands.command()
    async def muteUser(self,ctx:commands.Context,user:discord.Member,time:int=0,*,reason:str):
        """Mute a user for 'x' amount of duration"""
        try:
            duration = datetime.timedelta(seconds=time)
            if ctx.author.id == 725371378517147668:
                await user.timeout(duration,reason=reason)
                await ctx.send(embed=discord.Embed(
                    title=f":white_check_mark: Succesfully Muted {user.name.replace('#0', '')} for {time} seconds.",
                    color=discord.Color.green()
                ))
        except Exception as e:
            print(f"ERROR FOUND: {e}")
            
    @commands.command()
    async def unmuteUser(self,ctx:commands.Context,user:discord.Member,time:int=0,*,reason:str):
        """Unmute a user"""
        try:
            duration = datetime.timedelta(seconds=time)
            if ctx.author.id == 725371378517147668:
                await user.edit(timed_out_until=None)
                await ctx.send(embed=discord.Embed(
                    title=f":white_check_mark: Succesfully unmuted {user.name.replace('#0', '')}",
                    color=discord.Color.green()
                ))
        except Exception as e:
            print(f"ERROR FOUND: {e}")
            
    @commands.command()
    async def cases(self, ctx:discord.Message, user:discord.Member):
        """View moderation cases of a server"""
        file = f'serverSetting/{ctx.guild.id}/warns.json'
        if os.path.exists(file):
            with open(file, 'r', encoding='utf8') as f:
                warns = json.load(f)
        else:
            warns = {}
            
        if str(user.id) not in warns:
            embed=discord.Embed(
                title=f"**Cases Of {user.name.replace('#0', '')}**",
                description='<:moderation:1310219707017855066> **Warns:** 0',
                color=discord.Colour.dark_green()
            )
        else:
            embed=discord.Embed(
                title=f'**Cases Of {user.name.replace('#0', '')}**',
                description=f"<:moderation:1310219707017855066> **Warns:** {warns[str(user.id)]['warns']}"
            )
            
        await ctx.send(embed=embed)
        await ctx.message.delete()
        
    @commands.command()
    async def rules(self,ctx:commands.Context):
        """Rule template of the basement"""
        try:
            if ctx.author.id == 1278099905746964550 or ctx.author.id == 725371378517147668:
                embed=discord.Embed(
                    title="Server Rules",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.add_field(name="Rule #1", value="Follow [Discord TOS](https://discord.com/terms)", inline=False)
                embed.add_field(name="Rule #2", value="Don't keep coming back and rejoining the server (you're just plain annoying), **You can join back after 2 days**", inline=False)
                embed.add_field(name="Rule #3", value="Have fun", inline=False)
                embed.add_field(name="Rule #4", value="No porn or \"yiff\"", inline=False)
                embed.add_field(name="Rule #5", value="No arguments whatsoever or cause arguments, **EVERYONE INVOLVED WILL BE WARNED**", inline=False)
                embed.add_field(name="Rule #6", value="ABSOLUTELY NO SLURS", inline=False)
                embed.add_field(name="Rule #7", value="No begging for mod, Mod applications will be made available soon.", inline=False)
                
                embedKarma = discord.Embed(
                    title="Karma System",
                    description="The Karma system is a way to go up to leaderboards! If someone reacts to \":skull:\" or \":white_check_mark:\", you gain 1 karma point! However, if someone reacts to \":x:\", you LOSE a karma point.",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                
                embedKarma.add_field(name="Rule #1", value="Farming/gaining Karma through alt accounts is strictly banned and you will be reset back to 0.")
                embedKarma.add_field(name="Rule #2", value="Spamming :x:'s intentionally will lead to your karma being set to -10.")
                
                embed1 = discord.Embed(
                    title="Moderation Process",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                
                embed1.add_field(name="- Anyone with over 3 Warns willl be *MUTED FOR AN HOUR**",value="",inline=False)
                
                embedCred=discord.Embed(
                    title="SPONSORED BY HERO",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                await ctx.send(embed=embed)
                await ctx.send(embed=embedKarma)
                await ctx.send(embed=embed1)
                await ctx.send(embed=embedCred)
                
        except Exception as e:
            logging.error(traceback.format_exc())
async def setup(bot):
    await bot.add_cog(Moderation(bot))
        
