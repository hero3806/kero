import datetime
import logging
import os
import traceback
import discord
from discord.ext import commands
import json
from custom_extensions.jsonloaders import JSON
from custom_extensions.resourcefinder import Resource


class RuleEditModal(discord.ui.Modal, title="Edit Rule"):
    def __init__(self, rule_no: str, old_text: str, rules_path: str, guild_id: str):
        super().__init__()
        self.rule_no = rule_no
        self.rules_path = rules_path
        self.guild_id = guild_id

        self.rule_input = discord.ui.TextInput(
            label=f"Edit Rule #{rule_no}",
            default=old_text,
            style=discord.TextStyle.paragraph,
            required=True
        )
        self.add_item(self.rule_input)
        
    async def on_submit(self, interaction:discord.Interaction):
        rules_data = JSON.load_json(self.rules_path)
        rules = rules_data.get(self.guild_id, {})
        
        rules[self.rule_no] = self.rule_input.value
        rules_data[self.guild_id] = rules
        
        JSON.dump_json(self.rules_path, rules_data)
        
        embed=discord.Embed(
            title=f"<:tick:1352674451099095180> Updated Rule {self.rule_no}",
            description=rules[self.rule_no],
            color=discord.Color.green()
        )
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
class RuleSelect(discord.ui.Select):
    def __init__(self, rules:dict, rules_path:str, guild_id:str):
        self.rules_path = rules_path
        self.guild_id = guild_id
        options=[
            discord.SelectOption(label=f"Rules {key}",emoji="<:star:1352674534733385749>", description=value[:100]) for key, value in sorted(rules.items(), key=lambda x: int(x[0]))
        ]
        super().__init__(placeholder="Select a rule to view", options=options)
        
    async def callback(self, interaction:discord.Interaction):
        if interaction.user.get_role(1291345321867083807):
            rule_no = self.values[0].split(" ")[1]
            rules_data = JSON.load_json(self.rules_path)
            rules = rules_data.get(self.guild_id, {})
            
            if rule_no in rules:
                await interaction.response.send_modal(RuleEditModal(rule_no, rules[rule_no], self.rules_path, self.guild_id))
        else:
            interaction.response.send_message("You cannot use this feature!", ephemeral=True)
        
class Moderation(commands.Cog):
    """Moderation that is half-assed."""
    def __init__(self, client: commands.Bot):
        self.client = client
        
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
    @commands.has_permissions(ban_members=True)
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
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx:commands.Context,user:discord.User,*,reason:str = "No reason provided"):
        try:
            if ctx.author.get_role(1291345321867083807) or ctx.author.get_role(1291203849138344029):
                guild = ctx.guild
                
                await guild.ban(user=user, reason=reason)
                
                await ctx.message.add_reaction("<a:loading:1353023297700368464>")
                
                embed = discord.Embed(
                    title=f"<:tick:1352674451099095180> Successfully banned {user.name}",
                    description=f"Reason: {reason}",
                    color=discord.Color.green()
                )
                embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
                
                await ctx.message.remove_reaction("<a:loading:1353023297700368464>", ctx.bot)
                
                await ctx.send(embed=embed)
            else:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> Oh No!",
                    description="<:warning:1352674332928774144> You do not have permission to this command!",
                    color=discord.Color.red()
                ))
        except discord.Forbidden:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="I do not have enough permissions to ban this user! <:sob:1352674358962683986>",
                color=discord.Color.red()
            ))
        except discord.HTTPException as e:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Uh oh! An error occured.",
                description="Please try again later!! <:silly:1352921704376045638>",
                color=discord.Color.red()
            ))
            
    @commands.command()
    async def unban(self, ctx:commands.Context, user:str, reason:str = "No reason provided"):
        if not ctx.author.get_role(1291345321867083807) or ctx.author.get_role(1291203849138344029):
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="<:warning:1352674332928774144> You do not have permission to this command!",
                color=discord.Color.red()
            ))
            return
        
        guild = ctx.guild
        
        user_id = user.strip("<@!>")
        if not user_id.isdigit():
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="This user doesn't exist! <:sob:1352674358962683986>",
                color=discord.Color.red()
            ))
            return
        
        user_id = int(user_id)
        
        await ctx.message.add_reaction("<a:loading:1353023297700368464>")
        
        try:
            ban_entry = await guild.fetch_ban(discord.Object(id=user_id))
            
            await guild.unban(user=ban_entry.user, reason=reason)
            
            
            embed = discord.Embed(
                title=f"<:tick:1352674451099095180> Successfully unbanned {ban_entry.user.name}",
                description=f"Reason: {reason}",
                color=discord.Color.green()
            )
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)

            await ctx.message.remove_reaction("<a:loading:1353023297700368464>", ctx.bot)
            
            await ctx.send(embed=embed)
            
        except discord.NotFound:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="This user has not been banned!",
                color=discord.Color.red()
            ))
        except discord.Forbidden:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="I do not have enough permissions to unban this user! <:sob:1352674358962683986>",
                color=discord.Color.red()
            ))
        except discord.HTTPException as e:
            await ctx.send(embed=discord.Embed(
                title="<:x1:1352897564625862656> Uh oh! An error occured.",
                description="Please try again later!! <:silly:1352921704376045638>",
                color=discord.Color.red()
            ))
        
            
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
                    description="You are obligated to follow these rules and you are absolutely not allowed to bypass or find loopholes in these, if you disagree on a rule, please let server staff be known of your concerns. Have a good time!",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                
                
                rules_image_path = Resource.get_image("kerorules")
                moderation_image_path = Resource.get_image("keromoderation")
                
                with open(rules_image_path, "rb") as img_file:
                    rules_discord_file = discord.File(img_file, filename="image.png")
                    embed.set_image(url="attachment://image.png")
                    
                
                for rule_num, rule_txt in sorted(rules.items(), key=lambda x: int(x[0])):
                    embed.add_field(name=f"<:star:1352674534733385749> Rule #{rule_num}", value=rule_txt, inline=False)
                
                embed1 = discord.Embed(
                    title="Moderation Process",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                
                embed1.add_field(name="<:star:1352674534733385749> Muting",value="Anyone with over 3 Warns will be **Muted for 10 Minutes**. Any warns that our moderation team forgot (such as 6 warns but no mute) to take action on, that will count to as 1 mute and not count to another mute",inline=False)
                embed1.add_field(name="<:star:1352674534733385749> Banning",value="Anyone with over **3 mutes or 9 warns will be banned for one singular day**, if you get more than 3 mutes after the ban, it will be **extended to a 1 week mute and so on.**",inline=False)
                embed1.add_field(name="<:star:1352674534733385749> [ADMIN ONLY] 3 Strike System for Admins",value="Any admin that breaks serious rules (such as nazism, porn, slurs or unfair banning/kicking/muting/warning) will be **taken action on and the server owner (Watcher) and few admins** will decide whether it was a fair strike or not. Anyone that reaches **3 Strikes will be removed from the admin team** and a new admin will be chosen",inline=False)
                
                embed1.set_footer(text="Have a safe and sound time in Rishy's Basement! :)")
                with open(moderation_image_path, "rb") as img_file:
                    moderation_discord_file = discord.File(img_file, filename="image.png")
                    embed1.set_image(url="attachment://image.png")
                    
                    
                await ctx.send(embed=embed, file=rules_discord_file)
                await ctx.send(embed=embed1, file=moderation_discord_file)
                
        except Exception as e:
            logging.error(traceback.format_exc())
            
    @commands.command()
    async def change_rule(self, ctx:commands.Context):
        if ctx.author.get_role(1291345321867083807):
            rules_path = "serverSetting/1290743571023925279(Kingdom of Rishy's Basement)/rules.json"
            guild_id = str(ctx.guild.id)
            
            rules_data = JSON.load_json(rules_path)
            rules = rules_data.get(guild_id, {})
            
            if not rules:
                await ctx.send(embed=discord.Embed(
                        title="<:x1:1352897564625862656> No Rules on this server!",
                        description="Add new rules using \"`$add_rule <rule>`\"!"
                    ))
                return
            
            view = discord.ui.View()
            view.add_item(RuleSelect(rules,rules_path,guild_id))
            
            await ctx.send(embed=discord.Embed(
                title="<:help:1352921220038922314> Select the rule you want to change!",
                description="Undoing rule change is **IRREVERSABLE**! I recommend you to backup your old rule! <:silly:1352921704376045638>",
                color=discord.Color.from_rgb(224, 200, 255)
            ), view=view, ephemeral=True)
        else:
            embed=discord.Embed(
                title="<:x1:1352897564625862656> You are not an Admin!",
                description="Better luck next time! <:silly:1352921704376045638>",
                color=discord.Color.red()
            )
            embed.set_footer(text="P.S. Apply for admin/moderator")
            await ctx.send(embed=embed)
            
    @commands.command()
    async def rule(self, ctx:commands.Context, rule_no:str):
        try:
            rules_path = "serverSetting/1290743571023925279(Kingdom of Rishy's Basement)/rules.json"
            guild_id = str(ctx.guild.id)
            
            rules_data = JSON.load_json(rules_path)
            
            rules = rules_data.get(guild_id, {})
            
            if not rules:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> No Rules on this server!",
                    description="Add new rules using \"`$add_rule <rule>`\"!"
                ))
                return
                
            
            if int(rule_no) <= len(rules):
                embed=discord.Embed(
                    title=f"<:star:1352674534733385749> Rule #{rule_no}",
                    description=rules[rule_no],
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
                await ctx.send(embed=embed)
            else:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> Invalid rule number!",
                    description=f"Add a correct rule number! There are `{len(rules)}` in this server.",
                    color=discord.Color.red()
                ))  
        except Exception as e:
            print(e)
            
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
        
