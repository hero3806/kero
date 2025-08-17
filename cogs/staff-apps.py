import datetime
import json
import os
import discord
from discord.ext import commands

def load_json(file):
    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Corrupted JSON Resetting file: {file}")
        with open(file, "w", encoding="utf-8") as f:
            f.write("{}")
        return {}
    except FileNotFoundError:
        os.makedirs(os.path.dirname(file), exist_ok=True)
        with open(file, "w", encoding="utf-8") as f:
            f.write("{}")
        return {}

def dump_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
       
# @deprecated not used anymore...
@DeprecationWarning 
class GiveRole(discord.ui.Select):
    def __init__(self, user:discord.User|discord.Member):
        super().__init__(
            placeholder="Select Role",
            options=[
                discord.SelectOption(
                    label="Admin",
                    description="Give admin role",
                    emoji="🛠️"
                ),
                discord.SelectOption(
                    label="Moderator",
                    description="Give Moderator role",
                    emoji="🪖"
                )
            ]
        )
        
        self.user = user
        
    async def callback(self, inter:discord.Interaction):
        try:
            guild = inter.guild
            
            ADMIN_ROLE = guild.get_role(1359870033786044516)
            MOD_ROLE = guild.get_role(1359917572950331622)
            
            if self.values[0] == "Admin":
                await self.user.add_roles(ADMIN_ROLE)
                role = "Admin"
            else:
                await self.user.add_roles(MOD_ROLE)
                role = "Moderator"
                
            await inter.response.send_message("<:tick:1352674451099095180> Successfully added Roles!", ephemeral=True)
            
            role = "Admin" if self.values[0] == "Admin" else "Moderator"
            
            embed = discord.Embed(
                title="<:tick:1352674451099095180> Congrats!",
                description=f"<:help:1352921220038922314> You've been SELECTED as `{role}`!\n# Let's hope you don't abuse your role though...",
                color=discord.Color.from_rgb(224, 200, 255)
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            self.disabled = True
            
            await self.user.send(embed=embed)
        except Exception as e:
            print(e)
         
class DenyButton(discord.ui.Button):
    def __init__(self, user: discord.Member):
        super().__init__(
            label="Deny",
            style=discord.ButtonStyle.danger
        )
        self.user = user
        
    async def callback(self, interaction: discord.Interaction):
        
        await interaction.message.delete()
        
        embed = discord.Embed(
            description=f"<:x1:1352897564625862656> Application has been denied!",
            color=discord.Colour.red()
        )
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        await interaction.response.send_message(embed=embed)
        
    
    
class AcceptButton(discord.ui.Button):
    def __init__(self, user: discord.Member):
        super().__init__(
            label="Accept!",
            style=discord.ButtonStyle.green
        )
        self.user = user
        
    async def dm_user(self):
        user_dm = await self.user.create_dm()
        
        if user_dm:
            embed = discord.Embed(
                title="Congrats!",
                description=f"**<:tick:1352674451099095180> You have been promoted!**\nMake sure to check out https://discord.com/channels/1396434900801818685/1406410448710013119 for more info",
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            await self.user.send(embed=embed)
            
    async def send_info_embed(self):
        channel = self.user.guild.get_channel(1406410294854553690)
        
        if channel:
            embed = discord.Embed(
                title="<:tick:1352674451099095180> Welcome to the staff team!",
                description="Make sure to check out <#1406410448710013119> to start moderating!",
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            
            await channel.send(content=self.user.mention, embed=embed)
        
    async def callback(self, interaction:discord.Interaction):
        try:
            if not interaction.user.guild_permissions.manage_guild:
                await interaction.response.send_message("You are not authorized!", ephemeral=True)
                return
            
            role = interaction.guild.get_role(1406409449798897796)
            if role:
                await self.user.add_roles(role)
            else:
                embed = discord.Embed(
                    description=f"<:x1:1352897564625862656> An error occured while giving out role.",
                    color=discord.Colour.red()
                )
                return await interaction.response.send_message(embed=embed)
            
            embed = discord.Embed(
                description=f"<:tick:1352674451099095180> Succesfully promoted {self.user.display_name}",
                color=discord.Colour.from_rgb(224, 200, 255)
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            
            await self.dm_user()
            await self.send_info_embed()
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
            await interaction.message.edit(view=None)
        except Exception as e:
            print(e)
        
class StaffAppModal(discord.ui.Modal):
    def __init__(self):
        super().__init__(title="Apply for Staff")
        
        self.q1 = discord.ui.TextInput(
            label="Enter your Timezone",
            style=discord.TextStyle.short,
            placeholder="(KST, IST, UTC, etc...)",
            required=True
        )
        self.q2 = discord.ui.TextInput(
            label="Which football/soccer team do you support? ",
            style= discord.TextStyle.short,
            placeholder="Type any",
            required=True
        )
        
        self.q3 = discord.ui.TextInput(
            label="Do you have any experience in moderation?",
            style= discord.TextStyle.long,
            placeholder="if yes,Tell us the server you've modded in",
            required=True
        )
        
        self.q4 = discord.ui.TextInput(
            label="Can you be moderately active on the server?",
            style= discord.TextStyle.short,
            required=True
        )
        
        self.q5 = discord.ui.TextInput(
            label="Anything else?",
            style=discord.TextStyle.paragraph,
            required=False
        )
        
        self.questions = [self.q1, self.q2, self.q3, self.q4, self.q5]
        
        for question in self.questions:
            self.add_item(question)
        
    async def on_submit(self, inter:discord.Interaction):
        channel = inter.guild.get_channel(1396434901544341623)
        file = f"serverSetting/{inter.guild.id}/submitted.json"
        users = load_json(file=file)
        guild_id = str(inter.guild.id)
        
        if guild_id not in users:
            users[guild_id] = []

            
        users[guild_id].append(inter.user.id)
        
        embed = discord.Embed(
            title=f"Application: {inter.user.name}({inter.user.id})",
            color=discord.Color.from_rgb(224, 200, 255)
        )
        
        description = ""
        for question in self.questions:
            description += f"## {question.label}\n> {question.value}\n"
            
        embed.description = description
        
        dump_json(file, users)
        
        recorded_view = discord.ui.View(timeout=None)
        
        recorded_view.add_item(AcceptButton(user=inter.user))
        recorded_view.add_item(DenyButton(user=inter.user))
        
        await inter.response.send_message("<:tick:1352674451099095180> Your application has been recorded successfully!", ephemeral=True)
        await channel.send(embed=embed, view=recorded_view)
        
        
        
class StaffAppButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Apply!",
            style=discord.ButtonStyle.blurple
        )
        
    async def callback(self, inter:discord.Interaction):
        try:
            
            guild_id = str(inter.guild.id)
            file = f"serverSetting/{inter.guild.id}/submitted.json"
            
            try:
                users = load_json(file=file)
            except Exception as json_error:
                await inter.response.send_message("⚠️ Failed to load application data. Please contact staff.", ephemeral=True)
                me = inter.guild.get_member(725371378517147668)
                if me:
                    dm = await me.create_dm()
                    await dm.send(f"JSON Load Error:\n```py\n{str(json_error)}```")
                return
            
            if guild_id not in users:
                users[guild_id] = []

            if inter.user.id in users[guild_id]:
                await inter.response.send_message("<:x1:1352897564625862656> You have already applied for staff!", ephemeral=True)
                return
            
            dump_json(file,users)
            
            await inter.response.send_modal(StaffAppModal())
        except Exception as e:
            print(e)
            await inter.response.send_message("An error occured! Please try again later.")
            me = inter.guild.get_member(725371378517147668)
            
            if me is not None:
                try:
                    dm = await me.create_dm()
                    await dm.send(f"```py\n{str(e)}```")  # Convert exception to string
                    await dm.send(str(users))
                except Exception as dm_error:
                    print(f"Failed to send DM: {dm_error}")

class StaffApps(commands.Cog):
    """Cog for handling staff applications."""

    def __init__(self, client:commands.Bot):
        self.client = client
        
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def modapp(self, ctx:commands.Context):
        
        embed = discord.Embed(
            title="<:help:1352921220038922314> Staff Applications are Open.",
            description="Good luck on the staff applications!\n-# (no troll applications!)",
            color=discord.Color.from_rgb(224, 200, 255)
        )
        
        embed.set_footer(text="Report any issues to Hero!")
        
        view = discord.ui.View(timeout=None)
        
        view.add_item(StaffAppButton())
        
        await ctx.send(embed=embed, view=view)
    
    @commands.command()
    @commands.has_permissions(administrator=True)
    async def trainee_info(self, ctx:commands.Context):
        embed = discord.Embed(
            title="__<:help:1352921220038922314> Trainee Info__",
            description="Welcome to the trainee program! This message will show you the basics of moderating with a moderation bot called `Sapphire`!\nOur prefix for this server is `s!` or `!`",
            color=discord.Color.dark_red()
        )
        
        embed.add_field(
            name="<:warning:1352674332928774144> Warns",
            value="You shall warn people to punish them, after **3 warns**, you should mute them for 10m. ``` s!warn <user/user_id> <reason>```",
            inline=False
        )
        
        embed.add_field(
            name="<:mute:1356506728933621770> Mutes",
            value="After a person has aquired 3 warns or in other exceptions, you should mute them like this: ``` s!mute <user/user_id> <reason>```",
            inline=False
        )
        
        embed.add_field(
            name="<:file:1406591583595266168> Cases",
            value="You will be using this command a lot! This command helps you see a person's warns, mutes, kicks or bans! You will be using this to view amount of warns and mutes: ``` s!cases <user/user_id>```",
            inline=False
        )
        
        embed.add_field(
            name="<:star:1352674534733385749> Moderation System",
            value="We have a specific system of moderating people with offenses, anyone who breaks rules will go through this process:\n\n`3` Warns → `10m` Mute\n`3` Mutes → Permanent Ban",
            inline=False
        )
        
        #embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        await ctx.send(embed=embed)
        await ctx.message.delete()

async def setup(bot):
    await bot.add_cog(StaffApps(bot))