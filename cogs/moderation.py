import datetime
import logging
import os
import traceback
import discord
from discord.ext import commands
import json
from custom_extensions.jsonloaders import JSON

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
    async def add_rule(self, ctx:commands.Context,*, rule:str):
        """Adds a rule"""
        try:
            if ctx.author.id in [725371378517147668, 974348956010151976, 1049824457058955317, 706824237947682917, 1072157363345297448, 1271890618250956831]:
                path = "serverSetting/1290743571023925279(Kingdom of Rishy's Basement)/rules.json"
                guild_id = str(ctx.guild.id)
                rules_data = JSON.load_json(path)
            
                guild_rules = rules_data.get(guild_id, {})
                
                existing_numbers = [int(k) for k in guild_rules.keys()] if guild_rules else [0]
                new_rule_number = max(existing_numbers) +1
                
                guild_rules[str(new_rule_number)] = rule
                rules_data[guild_id] = guild_rules
                
                JSON.dump_json(path, rules_data)
                
                await ctx.send(embed=discord.Embed(
                    title=":white_check_mark: Successfully amended new rule!",
                    description=f"Rule #{new_rule_number}: {rule}",
                    color=discord.Color.green()
                ))
            else:
                await ctx.send("You are not permitted to enter new rules.")
        except:
            await ctx.send("An error occured! Please try again later.")
            logging.error(traceback.format_exc())
            
    @commands.command()
    async def remove_rule(self, ctx:commands.Context,*, number: str):
        """Removes a rule"""
        try:
            if ctx.author.get_role(1291345321867083807):
                path = "serverSetting/1290743571023925279(Kingdom of Rishy's Basement)/rules.json"
                guild_id = str(ctx.guild.id)
                
                rules_data = JSON.load_json(path)         
                guild_rules = rules_data.get(guild_id, {})
                
                rule_keys = sorted(map(int, guild_rules.keys()))
                
                if number in guild_rules:
                    del guild_rules[number]
                    
                    sorted_rules = sorted((int(k), v) for k, v in guild_rules.items())
                    renumbered_rules = {str(i+1): rule for i, (_, rule) in enumerate(sorted_rules)}
                    
                    rules_data[guild_id] = renumbered_rules
                    JSON.dump_json(path, rules_data)
                
                    await ctx.send(embed=discord.Embed(
                        title=":white_check_mark: Successfully removed the rule!",
                        color=discord.Color.green()
                    ))
                else:
                    await ctx.send(embed=discord.Embed(
                        title=":x: That rule number does not exist.",
                        color=discord.Color.red()
                    ))
            else:
                await ctx.send("You are not permitted to delete rules.")
        except:
            await ctx.send("An error occured! Please try again later.")
            logging.error(traceback.format_exc())
            
    @commands.command()
    async def rules(self,ctx:commands.Context):
        """Rule template of the basement"""
        try:
            if ctx.author.id == 1278099905746964550 or ctx.author.id == 725371378517147668:
                path = "serverSetting/1290743571023925279(Kingdom of Rishy's Basement)/rules.json"
                guild_id = str(ctx.guild.id)
                
                rules_data = JSON.load_json(file=path)
                
                rules = rules_data.get(guild_id, {})
                    
                embed=discord.Embed(
                    title="Server Rules",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                
                for rule_num, rule_txt in sorted(rules.items(), key=lambda x: int(x[0])):
                    embed.add_field(name=f"Rule #{rule_num}", value=rule_txt, inline=False)
                    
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
                
                embed1.add_field(name="Muting",value="Anyone with over 3 Warns will be **Muted for 10 Minutes**. Any warns that our moderation team forgot (such as 6 warns but no mute) to take action on, that will count to as 1 mute and not count to another mute",inline=False)
                embed1.add_field(name="Banning",value="Anyone with over **3 mutes or 9 warns will be banned for one singular day**, if you get more than 3 mutes after the ban, it will be **extended to a 1 week mute and so on.**",inline=False)
                embed1.add_field(name="[ADMIN ONLY] 3 Strike System for Admins",value="Any admin that breaks serious rules (such as nazism, porn, slurs or unfair banning/kicking/muting/warning) will be **taken action on and the server owner (Watcher) and few admins** will decide whether it was a fair strike or not. Anyone that reaches **3 Strikes will be removed from the admin team** and a new admin will be chosen",inline=False)
                await ctx.send(embed=embed)
                await ctx.send(embed=embedKarma)
                await ctx.send(embed=embed1)
                
        except Exception as e:
            logging.error(traceback.format_exc())
    
    @commands.command()
    async def rbsay(self, ctx:commands.Context,*,msg:str):
        channel = self.client.get_channel(1290743571594346509)
        
        await channel.send(msg)
    @commands.command()
    async def server_rules(self, ctx:commands.Context):
        rulesEmbed = discord.Embed(
            title=" GeneralRules",
            description="Official Rules and Laws for the RB Minecraft server, **The Members always come first, so don't be afraid to give constructive criticism to Hero, Foxy, awstaples or Watcher.**",
            color=discord.Color.from_rgb(38, 40, 43)
        )
        
        rules= [
            "No Stealing anything from any other player. [**32 Diamond Fine to the victim**]" ,
            "No Griefing without prior permission. [**1 Day Ban**]",
            "Don't go around killing people repeatedly without their consent. [**64 Diamond Fine to the victim (__If multiple times, 1 Day Ban__)**]",
            "Don't destroy other players' builds or items without prior permission. If you, or a nearby creeper, destroys something that isn't yours then you have to fix it to the best of your ability or you will be punished with the crime if owner wants to press charges [**1 Day Ban**]",
            "In case of public farms look for signs or book by the owner that says you are allowed to use the farm, if any questions, consult the staff",
            "No Squatting. You are not allowed to move into someone else's base or builds without their permission. [**Seizure of items in the base**]",
            "No killing player's pets (Tamed or not). [**32 Diamond Fine to the victim**]",
            "Please do not set-up these traps or pranks that may or may not involve death. Do not place these in crowded areas. [**64 Diamond Fine to the victim (__If multiple times, 1 week Ban__)**]",
            "Do not build farms, factories or shops in the housing district (spawn) or an authorized building that is not yours, you are free to build anything in your own land and plot [**Removal of plot and 5 Diamond Fine**]",
            "Prank wars and Friendly grief battles are allowed ONLY if both parties are willingly agreeing to it"
        ]

        propertyRulesEmbed = discord.Embed(
            title="Property Rules",
            description="These rules are to protect both public properties (such as Iron Farms, Public farms, etc.) and private properties (such as bases, private farms, etc.)",
            color=discord.Color.from_rgb(38, 40, 43)
        )
        
        propertyRules = [
            "All bases or plots need to be registered in <#1339259907802660915>, if not done so, your area will not be recognised as a base and any griefs (such as placing blocks, non-authorized entry, etc.) that have been caused on unclaimed land will NOT be taken action on.",
            "Places that are recognised as public property (such as Iron Farms, Mob farms, etc.) are allowed in but no griefs that cause damage to the property is not allowed [**10 Diamond Fine to the property owner**]",
            "Absolutely no griefs are allowed in other's bases unless the owner gives permission to cause grief or changes [**32 Diamond Fine**]",
            "You are required to follow the rules that have been given by the property owner (ex: no going to \"x\" place without permission, etc), Any rules made by property owners need to have a definitive fine placed in and a sign board OR a book with the rules need to be put in outside the property to be recognised as a property rule. [**Owner's Descision**]",
            "TNT is banned from being placed at Spawn Mountain. However, if the TNT is being used for a farm (such as tree farm) or netherite mining and is not destroying any other property outside that is claimed or unclaimed, then it is allowed [**1 Day ban**]"
        ]

        for i, v in enumerate(rules, start=1): rulesEmbed.add_field(name=f"Rule #{i}", value=v, inline=False)
        for i, v in enumerate(propertyRules, start=1): propertyRulesEmbed.add_field(name=f"Rule #{i}", value=v, inline=False)
        
        await ctx.send(embed=rulesEmbed)
        await ctx.send(embed=propertyRulesEmbed)
            
        
async def setup(bot):
    await bot.add_cog(Moderation(bot))
        
