from datetime import datetime, timedelta, timezone
import logging
import os
import re
import traceback
import discord
from discord.ext import commands
import json
from imports.jsonloaders import JSON
from imports.resourcefinder import Resource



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
        embed.timestamp = datetime.now(timezone.utc)
        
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
        if interaction.user.get_role(1368155985906237510):
            rule_no = self.values[0].split(" ")[1]
            rules_data = JSON.load_json(self.rules_path)
            rules = rules_data.get(self.guild_id, {})
            
            if rule_no in rules:
                await interaction.response.send_modal(RuleEditModal(rule_no, rules[rule_no], self.rules_path, self.guild_id))
        else:
            await interaction.response.send_message("You cannot use this feature!", ephemeral=True)
            
class ActionModal(discord.ui.Modal, title="New Report"):
    def __init__(self, user_id: int, warns_path: str):
        super().__init__()
        self.user_id = user_id
        self.warns_path = warns_path
        
        self.reason = discord.ui.TextInput(
            label="Reason",
            default="Enter a reason (optional)",
            style=discord.TextStyle.paragraph,
            required=False
        )
        
        self.mute_time = discord.ui.TextInput(
            label="Mute Time",
            default="Enter a mute amount [IN SECONDS].",
            style=discord.TextStyle.short,
            required=True
        )
        
        self.add_item(self.reason)
        self.add_item(self.mute_time)
        
    async def on_submit(self, inter: discord.Interaction):
        warns_data = JSON.load_json(file=self.warns_path)
        guild_id = str(inter.guild.id)
        user_id = str(self.user_id)
        
        if guild_id not in warns_data:
            warns_data[guild_id] = {}
            
        if user_id not in warns_data[guild_id]:
            warns_data[guild_id][user_id] = {"warns":0, "mutes":0, "reasons": []}
        
        reason = self.reason.value if self.reason.value else "No Reason Provided"
        mute_time = int(self.mute_time.value)
        
        warns_data[guild_id][user_id]["mutes"] += 1
        warns_data[guild_id][user_id]["reasons"].append({
            "type": "mutes",
            "reason": reason,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "duration": mute_time
        })
        
        JSON.dump_json(self.warns_path, warns_data)
        
        user = inter.guild.get_member(self.user_id)
        if user:
            time_delta = timedelta(seconds=mute_time)
            await user.edit(timed_out_until=discord.utils.utcnow() + time_delta, reason=reason)
            
        embed = discord.Embed(
            title="<:tick:1352674451099095180> Successfully created report!",
            description=""
        )
class ReportButtons(discord.ui.Button):
    def __init__(self, user_id: int, warns_path: str, messaged_embed):
        super().__init__(label="Create Report", style=discord.ButtonStyle.danger)
        self.user_id = user_id
        self.warns_path = warns_path
        self.messaged_embed = messaged_embed
    async def callback(self, inter:discord.Interaction):
        await inter.response.send_modal(ActionModal(self.user_id, self.warns_path))
        
class Moderation(commands.Cog):
    """Moderation that is half-assed."""
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.Cog.listener()
    async def on_guild_join(self, guild:discord.Guild):
        path = f"serverSetting/{str(guild.id)}"
        try:
            os.makedirs(path)
            print("Making dir:" + path)
        except:
            with open('warns.json', 'f', encoding='utf8') as f:
                json.load(f)
            print("Dir exists! " + path)
            self.client.remove_listener()
            
    """
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        

        filtering=[
            "nigga", "nigger", "niga", "nibba", 
            "n!gga", "knitters", "nickgur", "knitter",
            "knigga", "reggin", "nigers", "niger", 
            "negro", "reggin", "aggin", "几丨ᎶᎶ乇尺",
            "nikher", "negga", "negger", "nagga",
            "njgga", "nebba", "nebber", "nibber",
            "nagger", "njgger", "niggr", "nigg",
            "niggers", "neggars", "niqqa", "niqqer",
            "niqq", "niqqa", "n!qqa", "niqqers",
            "nigro", "niqro", "digga", "𝓷𝓲𝓰𝓰𝓮𝓻𝓼"
            "𝓷𝓲𝓰𝓰𝓮𝓻", "𝓷𝓲𝓰𝓰", "neqqer", "neqqa",
            "naqqa", "naqqer", "naqer", "niqer",
            "niqq", "naqq", "neqq"
        ]
        
        def slur_to_pattern(word):
            # Map of common character substitutions
            substitutions = {
                'a': '[a@4]+',
                'b': '[b8]+',
                'e': '[e3]+',
                'g': '[gq96]+',
                'i': '[i1!l|]+',
                'k': '[k]+',
                'n': '[n]+',
                'o': '[o0]+',
                'r': '[r]+',
                's': '[s5$]+',
                'u': '[u]+'
            }

            pattern = ''
            for char in word:
                if char.lower() in substitutions:
                    pattern += substitutions[char.lower()] + r'[\W_]*'
                else:
                    pattern += re.escape(char) + r'+[\W_]*'
            return pattern
        
        root_slurs = [
            "nigga", "nigger", "nibba", "niga",
            "niba", "nagga", "nagger", "nickher",
            "negro", "niggas", "niggers"
        ]
        
        regex_patterns = [slur_to_pattern(word) for word in root_slurs]
        combined_pattern = r"(?i)\b(" + "|".join(regex_patterns) + r")\b"
        compiled_pattern = re.compile(combined_pattern)

        
        if compiled_pattern.search(message.content):
            await message.delete()
            msg=f"{message.author.mention} this man cannot stop being racist lmfao he should fr kill himself" if message.author.id != 1360234940033404958 else  f"{message.author.mention} bro is NOT getting camille at this rate :pray:"
            await message.channel.send(msg)
            await message.author.create_dm()
            await message.author.send("L")
    """
    
    @commands.has_permissions(moderate_members=True)
    @commands.hybrid_command(name="warn", description="Warns a user")
    async def warn(self, ctx:commands.Context, user:discord.User,*, reason:str = "No reason provided"):
        try:
            
            guild = ctx.guild
            guild_id = str(guild.id)
            
            user_id = str(user.id)
            reports_channel = guild.get_channel(1358436604741419220)
            file=f"serverSetting/{guild_id}/warns.json"
            
            warns_data = JSON.load_json(file)
                    
            if guild_id not in warns_data:
                warns_data[guild_id] = {}

            if user_id not in warns_data[guild_id]:
                warns_data[guild_id][user_id] = {"warns": 0, "reasons": []}
                
            warns_data[guild_id][user_id]["warns"] += 1
            warns_data[guild_id][user_id]["reasons"].append({"type": "warn", "reason": reason, "timestamp": datetime.now(timezone.utc).isoformat()})
            user_warns = warns_data[guild_id][user_id]["warns"]
            
            JSON.dump_json(file, warns_data)
                
            embed = discord.Embed(
                title=f"<:tick:1352674451099095180> Successfully warned `{user.name}`!",
                description="You should use `$cases <userid/user>` to check out their entire case list! <:silly:1352921704376045638>",
                color=discord.Color.green()
            )
            
            embed.add_field (name="Warn Details:", value=f"Name: `{user.name}`\nWarns: `{user_warns}`\nUser ID: `{user_id}`\nReason: `{reason}`")
            embed.timestamp = datetime.now(timezone.utc)
            
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
                if (user_warns%3) == 0:
                    report_embed = discord.Embed(
                        title="<:warning:1352674332928774144> New Report!",
                        description="This User has reached a punishment!",
                        color=discord.Color.yellow()
                    )
                    
                    report_embed.add_field(
                        name="User Details",
                        value=f"> Name: `{user.name}`\n> Warns: `{user_warns}`\n> User ID: `{user_id}`",
                        inline=False
                    )
                    
                    message_embeded = reports_channel.send(embed=report_embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except Exception as e:
            print(logging.error(traceback.format_exc()))
            
    @commands.has_permissions(moderate_members=True)
    @commands.hybrid_command(name="mute", description="Mutes a user")
    async def mute(self, ctx:commands.Context, user:discord.Member, time:int,*, reason:str = "No reason provided"):
        try:
            allowed_roles = {1291203849138344029, 1291345321867083807, 1290744543544741889, 1356513248480071750}
            
            # Check if the user has any of the roles
            if not any(role.id in allowed_roles for role in ctx.author.roles):
                await ctx.send("You are not authorized for this command.")
                return

        # Check if the user is an admin or has a higher role
            if user.guild_permissions.administrator:
                await ctx.send("I cannot mute an administrator.")
                return

            # Check if the bot has permission to timeout members
            if not ctx.guild.me.guild_permissions.moderate_members:
                await ctx.send("I do not have permission to mute members.")
                return
            
            time_delta = timedelta(seconds=time)
            try:
                await user.edit(timed_out_until=discord.utils.utcnow() + time_delta, reason=reason)
            except discord.Forbidden:
                await ctx.send("I do not have permission to mute this user.")
                return
            except discord.HTTPException:
                await ctx.send("Failed to mute the user due to an API error.")
                return
            
            guild_id = str(ctx.guild.id)
            user_id = str(user.id)  
            
            file = f'serverSetting/{ctx.guild.id}/warns.json'
            
            warns_data = JSON.load_json(file)
            
            if guild_id not in warns_data:
                warns_data[guild_id] = {}
            
            if user_id not in warns_data[guild_id]:
                warns_data[guild_id][user_id] = {"mutes": 0, "reasons": []}
                
            user_mutes = warns_data[guild_id][user_id].get("mutes", 0)
            user_reasons = warns_data[guild_id][user_id].get("reasons", [])
            
            
            user_mutes +=1
            user_reasons.append({
                "type": "mute", 
                "reason": reason, 
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "duration": time
            })
            
            warns_data[guild_id][user_id]["mutes"] = user_mutes
            warns_data[guild_id][user_id]["reasons"] = user_reasons
            warns_data[guild_id][user_id]["duration"] = time
            
            JSON.dump_json(file, warns_data)
            
            embed = discord.Embed(
                title=f"<:tick:1352674451099095180> Successfully Muted `{user.name}`!",
                description="You should use `$cases <userid/user>` to check out their entire case list! <:silly:1352921704376045638>",
                color=discord.Color.green()
            )
                
            embed.add_field (name="Mute Details:", value=f"Name: `{user.name}`\nMutes: `{user_mutes}`\nUser ID: `{user_id}`\nReason: `{reason}`")
            embed.timestamp = datetime.now(timezone.utc)
            
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except Exception as e:
            print(e)
        
    @commands.hybrid_command(name="cases", description="Shows a user's cases")
    async def cases(self, ctx:commands.Context, user:discord.User):
        """View moderation cases of a server"""
        try:
            allowed_roles = {1291203849138344029, 1291345321867083807, 1290744543544741889, 1356513248480071750}
            
            # Check if the user has any of the roles
            if not any(role.id in allowed_roles for role in ctx.author.roles):
                await ctx.send("You are not authorized for this command.")
                return
            
            guild_id = str(ctx.guild.id)
            user_id = str(user.id)
            
            file = f'serverSetting/{ctx.guild.id}/warns.json'
            
            warns_data = JSON.load_json(file)
            
            if guild_id not in warns_data or user_id not in warns_data[guild_id]:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> No warns for this user!",
                    description="This user is clean! If you want to warn someone however, you can do this by using `$warn <user> <reason(optional)>`! <:silly:1352921704376045638>",
                    color=discord.Color.red()
                ))
                return
                
            
            user_warns = warns_data[guild_id][user_id].get("warns", 0)
            user_mutes = warns_data[guild_id][user_id].get("mutes", 0)
            user_reasons = warns_data[guild_id][user_id].get("reasons", [])
            
            embed = discord.Embed(
                title=f"<:help:1352921220038922314> `{user.name}`'s Cases",
                description="This command shows all the cases of this users from warns to mutes! Use `$warn <user> <reason/optional>` to warn someone or `$removecase <user> <index>` to unwarn someone! <:silly:1352921704376045638>",
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            
            now = datetime.now(timezone.utc)
            
            warnings_list = ""
            
            for index, warning in enumerate(user_reasons, start=1):
                reason = warning["reason"]
                type = warning["type"]
                
                emoji = "<:warning:1352674332928774144>" if type == "warn" else "<:mute:1356506728933621770>"
                timestamp = datetime.fromisoformat(warning["timestamp"])
                
                if timestamp.date() == now.date():
                    formatted_time = f"Today at {timestamp.strftime('%I:%M %p')}"
                elif timestamp.date() == (now.date().replace(day=now.day - 1)):
                    formatted_time = f"Yesterday at {timestamp.strftime('%I:%M %p')}"
                else:
                    formatted_time = timestamp.strftime('%d %B %Y at %I:%M %p')
                
                warnings_list += f"{index}. {emoji} **{reason}** - `{formatted_time}`\n"

            if not warnings_list:
                warnings_list = "No warnings found."
                
            embed.add_field(name="Cases", value=warnings_list, inline=False)
            embed.add_field(name="Details", value=f"<:warning:1352674332928774144> Warns: `{user_warns}`\n<:mute:1356506728933621770> Mutes: `{user_mutes}`")
            embed.set_thumbnail(url=ctx.guild.icon)
            embed.timestamp = now
            
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except Exception as e:
            print(e)
            print(logging.error(traceback.format_exc()))
    
    @commands.hybrid_command(name="removecase", description="Removes a Case")
    async def removecase(self, ctx:commands.Context,user:discord.User, index:int):
        allowed_roles = {1291203849138344029, 1291345321867083807, 1290744543544741889, 1356513248480071750}
        
        # Check if the user has any of the roles
        if not any(role.id in allowed_roles for role in ctx.author.roles):
            await ctx.send("You are not authorized for this command.")
            return
        
        guild_id = str(ctx.guild.id)
        user_id = str(user.id)
        file = f'serverSetting/{ctx.guild.id}/warns.json'
        
        warns_data = JSON.load_json(file)
        
        user_warns = warns_data[guild_id][user_id].get("warns", 0)
        user_mutes = warns_data[guild_id][user_id].get("mutes", 0)
        user_reasons = warns_data[guild_id][user_id].get("reasons", [])
    
        if index < 1 or index > len(user_reasons):
            await ctx.send("Please provide a valid index number!")
            return

        removed_warn = user_reasons.pop(index-1)
        if removed_warn["type"] == "warn":
            user_warns -= 1
        else:
            user_mutes -= 1
        
        warns_data[guild_id][user_id]["warns"] = user_warns
        warns_data[guild_id][user_id]["reasons"] = user_reasons
        
        JSON.dump_json(file,warns_data)
        
        embed = discord.Embed(
            title=f"<:tick:1352674451099095180> Successfully removed `Case #{index}`",
            description=f"Reason: {removed_warn['reason']}",
            color=discord.Color.green()
        )
        
        embed.timestamp = datetime.now(timezone.utc)
        
        if isinstance(ctx, commands.Context):  # Prefix Command
            await ctx.send(embed=embed)
        else:  # Slash Command (Interaction)
            await ctx.interaction.response.send_message(embed=embed)
    
        
    @commands.has_permissions(manage_guild=True)
    @commands.hybrid_command(name="addrule", description="Amend or Add a rule")
    async def add_rule(self, ctx: commands.Context, *, rule: str):
        """Adds a rule"""
        try:
            guild_id = str(ctx.guild.id)
            path = f"serverSetting/{guild_id}/rules.json"
            rules_data = JSON.load_json(path)

            guild_rules = rules_data.get(guild_id, {})
            existing_numbers = [int(k) for k in guild_rules.keys()] if guild_rules else [0]
            new_rule_number = max(existing_numbers) + 1

            guild_rules[str(new_rule_number)] = rule
            rules_data[guild_id] = guild_rules

            JSON.dump_json(path, rules_data)

            await ctx.send(embed=discord.Embed(
                title=":white_check_mark: Successfully amended new rule!",
                description=f"Rule #{new_rule_number}: {rule}",
                color=discord.Color.green()
            ))
        except Exception as e:
            await ctx.send("An error occurred! Please try again later.")
            logging.error(traceback.format_exc())


    @commands.has_permissions(ban_members=True)
    @commands.hybrid_command(name="ban", description="Ban a user.")
    async def ban(self, ctx:commands.Context,user:discord.Member,*,reason:str = "No reason provided"):
        try:
            allowed_roles = {1291203849138344029, 1291345321867083807, 1290744543544741889, 1356513248480071750}
        
        # Check if the user has any of the roles
            if not any(role.id in allowed_roles for role in ctx.author.roles):
                await ctx.send("You are not authorized for this command.")
                return
            
            guild = ctx.guild
            guild_id = str(guild.id)
            user_id = str(user.id)
            file = f'serverSetting/{ctx.guild.id}/warns.json'
            
            warns_data = JSON.load_json(file)
            
            if guild_id not in warns_data:
                warns_data[guild_id] = {}
            
            if user_id not in warns_data[guild_id]:
                warns_data[guild_id][user_id] = {"bans": 0, "reasons": []}
                
            user_bans = warns_data[guild_id][user_id].get("bans", 0)
            user_reasons = warns_data[guild_id][user_id].get("reasons", [])
            
            
            user_bans +=1
            user_reasons.append({
                "type": "ban", 
                "reason": reason, 
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            
            if user.guild_permissions.administrator:
                await ctx.send("I cannot mute an administrator.")
                return

            # Check if the bot has permission to timeout members
            if not ctx.guild.me.guild_permissions.moderate_members:
                await ctx.send("I do not have permission to mute members.")
                return
            
            await guild.ban(user=user, reason=reason)
            
            
            
            embed = discord.Embed(
                title=f"<:tick:1352674451099095180> Successfully Banned `{user.name}`!",
                description="You should use `$cases <userid/user>` to check out their entire case list! <:silly:1352921704376045638>",
                color=discord.Color.green()
            )
                
            embed.add_field (name="Ban Details:", value=f"Name: `{user.name}`\nBans: `{user_bans}`\nUser ID: `{user_id}`\nReason: `{reason}`")
            embed.timestamp = datetime.now(timezone.utc)
            
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except discord.Forbidden:
            embed = discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="I do not have enough permissions to ban this user! <:sob:1352674358962683986>",
                color=discord.Color.red()
            )
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except discord.HTTPException as e:
            embed=discord.Embed(
                title="<:x1:1352897564625862656> Uh oh! An error occured.",
                description="Please try again later!! <:silly:1352921704376045638>",
                color=discord.Color.red()
            )
            
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
            
            
    @commands.has_permissions(ban_members=True)
    @commands.hybrid_command(name="unban", description="Unban a user.")
    async def unban(self, ctx:commands.Context, user:str, reason:str = "No reason provided"):
        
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
            embed.timestamp = datetime.now(timezone.utc)

            await ctx.message.remove_reaction("<a:loading:1353023297700368464>", ctx.bot)

            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
            
        except discord.NotFound:
            embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="This user has not been banned!",
                color=discord.Color.red()
            )
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except discord.Forbidden:
            embed=discord.Embed(
                title="<:x1:1352897564625862656> Oh No!",
                description="I do not have enough permissions to unban this user! <:sob:1352674358962683986>",
                color=discord.Color.red()
            )
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        except discord.HTTPException as e:
            embed=discord.Embed(
                title="<:x1:1352897564625862656> Uh oh! An error occured.",
                description="Please try again later!! <:silly:1352921704376045638>",
                color=discord.Color.red()
            )
            if isinstance(ctx, commands.Context):  # Prefix Command
                await ctx.send(embed=embed)
            else:  # Slash Command (Interaction)
                await ctx.interaction.response.send_message(embed=embed)
        
            
    @commands.has_permissions(manage_guild=True)
    @commands.hybrid_command(name="removerule", description="Removes a rule.")
    async def remove_rule(self, ctx: commands.Context, *, number: str):
        """Removes a rule"""
        try:
            guild_id = str(ctx.guild.id)
            path = f'serverSetting/{guild_id}/rules.json'

            rules_data = JSON.load_json(path)
            guild_rules = rules_data.get(guild_id, {})

            if number in guild_rules:
                del guild_rules[number]

                sorted_rules = sorted((int(k), v) for k, v in guild_rules.items())
                renumbered_rules = {str(i + 1): rule for i, (_, rule) in enumerate(sorted_rules)}

                rules_data[guild_id] = renumbered_rules
                JSON.dump_json(path, rules_data)

                embed = discord.Embed(
                    title=":white_check_mark: Successfully removed the rule!",
                    color=discord.Color.green()
                )
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title=":x: That rule number does not exist.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
        except Exception as e:
            await ctx.send("An error occurred! Please try again later.")
            logging.error(traceback.format_exc())

    
    @commands.has_permissions(manage_guild=True)
    @commands.hybrid_command(name="rules", description="Shows the current rule list.")
    async def rules(self,ctx:commands.Context, ruleType:str=None):
        """Rule template of the basement"""
        try:
            # For RBSMP
            if ruleType == "smp":
                smp_rules = [
                    "No killing unless both parties have agreed to a duel.  If you make someone hit you and you jump off or die in any other means intentionally, then the charges will not be counted and a court trial can be held to challenge this.\n\n<:warning:1352674332928774144> **25 <:diamond:1383823299624042508>**",
                    "No griefing other people's properties\n\n<:warning:1352674332928774144> **Rebuilding Property + 50 <:diamond:1383823299624042508>**",
                    "No entering other people's properties without prior permission\n\n<:warning:1352674332928774144> **10 <:diamond:1383823299624042508>**",
                    "No stealing stuff (This rule is disregarded during no rule sundays.\n\n<:warning:1352674332928774144> **Return of items + 15 <:diamond:1383823299624042508>**",
                    "No killing other people's pets or animals without prior permission.\n\n<:warning:1352674332928774144> **1 day ban [IF PET] + 25 Diamonds**",
                    "Failure on not attending a court trial is not allowed, any other personal reasons are an exceptions and the admins decide whether or not action should be taken.\n\n<:warning:1352674332928774144> **1 day ban**"
                ]
                
                special_smp_rules = [
                    "All members should live near spawn (300 Block Radius) for the first `2` weeks\n\n<:warning:1352674332928774144> **Removal of property**",
                    "Diamonds Armour (Tools are an exception) is not allowed for the first week\n\n<:warning:1352674332928774144> **Removal of armour**",
                    "Netherite Armour (Tools are an exception) and elytras are not allowed for the first `3` weeks\n\n<:warning:1352674332928774144> **Removal of armour/elytra** ",
                    "`No Rule Sundays:` People are allowed to do PVP and steal without any consequences, **Griefing is still prohibted**",
                ]
                
                rules_embed = discord.Embed(
                    title="SMP Basic Rules",
                    description="<a:grassanimated:1383826253546655795> These are official the official rules for the Rishy's Basement SMP, You are required to follow these rules for proper server function.",
                    color=discord.Color.from_rgb(35, 36, 37)
                )
                
                # Loop on the array till embed is filled with rules
                for index, rule in enumerate(smp_rules, start=1):
                    rules_embed.add_field(name=f"<:goldblock:1383825907579617300> Rule #{index}", value=rule)
                    
                special_rules_embed = discord.Embed(
                    title="Special SMP Rules",
                    description="<a:grassanimated:1383826253546655795> These are special rules that may expire overtime and will be removed, these are temporary and can be changed accordingly.",
                    color=discord.Color.from_rgb(35, 36, 37)
                )
                
                special_rules_embed.set_footer(text="Have fun in RBSMP! :D")
                for index, rule in enumerate(special_smp_rules, start=1):
                    special_rules_embed.add_field(name=f"<:goldblock:1383825907579617300> Rule #{index}", value=rule)
                    
                smp_rules_image_path = Resource.get_image("smprules")
                special_smp_rules_image_path = Resource.get_image("specialsmprules")
                
                with open(smp_rules_image_path, "rb") as rules_img, open(special_smp_rules_image_path, "rb") as special_rules_img:
                    smp_discord_file = discord.File(rules_img, filename="rules.png")
                    special_discord_file = discord.File(special_rules_img, filename="special.png")

                    # Set unique attachment URLs
                    rules_embed.set_image(url="attachment://rules.png")
                    special_rules_embed.set_image(url="attachment://special.png")
                    
                await ctx.send(embeds=[rules_embed, special_rules_embed], files=[smp_discord_file, special_discord_file])
                return
            
            path = f"serverSetting/{ctx.guild.id}/rules.json"
            guild_id = str(ctx.guild.id)
            
            rules_data = JSON.load_json(file=path)
            
            rules = rules_data.get(guild_id, {})
                
            embed=discord.Embed(
                title="Server Rules",
                description="You are obligated to follow these rules and you are absolutely not allowed to bypass or find loopholes in these, if you disagree on a rule, please let server staff be known of your concerns. Have a good time!",
                color=discord.Color.from_rgb(35, 36, 37)
            )
            
            
            rules_image_path = Resource.get_image("kerorules")         
            
            for rule_num, rule_txt in sorted(rules.items(), key=lambda x: int(x[0])):
                embed.add_field(name=f"<:star:1352674534733385749> Rule #{rule_num}", value=rule_txt, inline=False)

            embed.set_footer(text="Have a safe and sound time in Rishy's Basement! :)")
            
            with open(rules_image_path, "rb") as rules_img:
                rules_discord_file = discord.File(rules_img, filename="rules.png")

                # Set unique attachment URLs
                embed.set_image(url="attachment://rules.png")

                # Send both embeds with correct images
                if isinstance(ctx, commands.Context):  # Prefix Command
                    await ctx.send(embed=embed, file=rules_discord_file)
                else:  # Slash Command (Interaction)
                    await ctx.interaction.response.send_message(embed=embed, file=rules_discord_file)

                
        except Exception as e:
            logging.error(traceback.format_exc())
            
    @commands.has_permissions(manage_guild=True)
    @commands.hybrid_command(name="changerule", description="Change a rule")
    async def change_rule(self, ctx: commands.Context):
        """Change an existing rule"""
        rules_path = f"serverSetting/{ctx.guild.id}/rules.json"
        guild_id = str(ctx.guild.id)

        rules_data = JSON.load_json(rules_path)
        rules = rules_data.get(guild_id, {})

        if not rules:
            embed = discord.Embed(
                title="<:x1:1352897564625862656> No Rules on this server!",
                description="Add new rules using \"`$add_rule <rule>`\"!"
            )
            await ctx.send(embed=embed)
            return

        view = discord.ui.View()
        view.add_item(RuleSelect(rules, rules_path, guild_id))

        embed = discord.Embed(
            title="<:help:1352921220038922314> Select the rule you want to change!",
            description="Undoing rule change is **IRREVERSIBLE**! I recommend you to back up your old rule! <:silly:1352921704376045638>",
            color=discord.Color.from_rgb(224, 200, 255)
        )
        await ctx.send(embed=embed, view=view, ephemeral=True)


    @commands.has_permissions(manage_guild=True)
    @commands.hybrid_command(name="rule", description="Preview a rule")
    async def rule(self, ctx: commands.Context, rule_no: str):
        """Preview a specific rule"""
        try:
            rules_path = f"serverSetting/{ctx.guild.id}/rules.json"
            guild_id = str(ctx.guild.id)

            rules_data = JSON.load_json(rules_path)
            rules = rules_data.get(guild_id, {})

            if not rules:
                embed = discord.Embed(
                    title="<:x1:1352897564625862656> No Rules on this server!",
                    description=f"Add new rules using \"`$add_rule <rule>`\"!"
                )
                await ctx.send(embed=embed)
                return

            if int(rule_no) == 34:
                embed = discord.Embed(
                    title=f"<:star:1352674534733385749> Rule #{rule_no}",
                    description="Always send porn and jerk off to angry birds (you're required to jerk off to kids if you're 18+)",
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.set_footer(text="This is a joke! Do NOT take this seriously.")
                embed.timestamp = datetime.now(timezone.utc)
                await ctx.send(embed=embed)
                return
            if int(rule_no) <= len(rules):
                embed = discord.Embed(
                    title=f"<:star:1352674534733385749> Rule #{rule_no}",
                    description=rules[rule_no],
                    color=discord.Color.from_rgb(38, 40, 43)
                )
                embed.timestamp = datetime.now(timezone.utc)
                await ctx.send(embed=embed)
            else:
                embed = discord.Embed(
                    title="<:x1:1352897564625862656> Invalid rule number!",
                    description=f"Add a correct rule number! There are `{len(rules)}` in this server.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
        except Exception as e:
            logging.error(traceback.format_exc())
            
    @commands.has_permissions(manage_guild=True)
    @commands.command()
    async def rbsay(self, ctx:commands.Context,*,msg:str):
        channel = self.client.get_channel(1290743571594346509)
        
        await channel.send(msg)
async def setup(bot):
    await bot.add_cog(Moderation(bot))

