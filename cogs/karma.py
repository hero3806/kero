import discord
import os
import json
from discord.ext import commands

class Karma(commands.Cog):
    """Karma system, Skull emojis and tick emojis is +1 Karma and X emoji is -1 Karma."""
    def __init__(self, client: commands.Bot):
        self.client = client
        self.reacted_users = {}
        
    def load_json(self, file):
        os.makedirs(os.path.dirname(file), exist_ok=True)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    karma = json.load(f)
            else:
                karma = {}
        except json.JSONDecodeError:
            karma = {}
            
        return karma
        
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction: discord.Reaction, user: discord.User):
        message = reaction.message
        if user.bot: return
        if message.author.bot: return
        if user == message.author:
            print("the author reacted to his own message, not very skibidi")
            return
        message = reaction.message
        message_id = message.id
        user_id = str(message.author.id)
        reacter_id = str(user.id)
        guild = message.guild
        guild_id = message.guild.id
        
        if message_id not in self.reacted_users:
            self.reacted_users[message_id] = set()
            
        if reacter_id in self.reacted_users[message_id]:
            print("THE GUY ALREADY REACTED. NO MORE KARMA FARMING LMAOOO")
            return
        
        file = f"serverSetting/{str(guild_id)}({guild.name})/karma.json"
        
        karma = self.load_json(file)
                
        if reaction.emoji == "💀" or reaction.emoji == "✅":
            
            self.reacted_users[message_id].add(reacter_id)
            
            if user_id not in karma:
                karma[user_id] = {"karma": 1}
                print("Making karma dir for user")
            else:
                karma[user_id]["karma"] += 1
                print("+1 Karma")
                
            with open(file, "w", encoding="utf8") as f:
                json.dump(karma, f, sort_keys=True, indent=4, ensure_ascii=False)
                
        if reaction.emoji == "❌":
            
            self.reacted_users[message_id].add(reacter_id)
            
            if user_id not in karma:
                karma[user_id] = {"karma": 0}
                print("Making karma dir for user")
            else:
                karma[user_id]["karma"] -= 1
                print("-1 Karma")
                
            with open(file, "w", encoding="utf8") as f:
                json.dump(karma, f, sort_keys=True, indent=4, ensure_ascii=False)
                
    @commands.Cog.listener()
    async def on_reaction_remove(self, reaction: discord.Reaction, user: discord.User):
        message = reaction.message
        message_id = message.id
        guild = message.guild
        guild_id = guild.id
        user_id = str(message.author.id)
        reacter_id = str(user.id)
        
        file = f"serverSetting/{str(guild_id)}({guild.name})/karma.json"
        
        karma = self.load_json(file)
        
        if message_id in self.reacted_users and reacter_id in self.reacted_users[message_id]:
            if user_id in karma:
                if reaction.emoji in ["💀", "✅"]: 
                    karma[user_id]["karma"] -= 1
                    print("-1 Karma due to reaction removal")
                elif reaction.emoji == "❌":
                    karma[user_id]["karma"] += 1
                    print("+1 Karma due to reaction removal")
                else:
                    print(f"No existing karma entry for user {user_id}. Ignoring reaction removal.")
                    
                with open(file, "w", encoding="utf8") as f:
                    json.dump(karma, f, sort_keys=True, indent=4, ensure_ascii=False)
                        
                self.reacted_users[message_id].remove(reacter_id)
                print("ok fine you can react again")
            
    @commands.command()
    async def leaderboard(self, ctx:commands.Context):
        """View Karma Leaderboard"""
        file = f"serverSetting/{str(ctx.guild.id)}({ctx.guild.name})/karma.json"
        
        embed = discord.Embed(
            title="Server Leaderboard",
            color=discord.Color.from_rgb(38, 40, 43)
        )
        embed.set_thumbnail(url=ctx.guild.icon)
        
        karma = self.load_json(file)
        
        if not karma:
            embed.description = "No karma in this server."
            await ctx.send(embed=embed)
        
        sorted_karma = sorted(karma.items(), key=lambda x: x[1]["karma"], reverse=True)
        top_10 = sorted_karma[:10]
        
        description = ""
        for index, (user_id, data) in enumerate(top_10, start=1):
            user = ctx.guild.get_member(int(user_id)) or f"User {user_id}"
            karma_points = data["karma"]
            description += f"**{index}. {user}** > {karma_points} Karma\n"
            
        embed.description = description
        await ctx.send(embed=embed)
        
    @commands.command()
    async def karma(self, ctx:commands.Context, user:discord.User):
        """View a user's karma"""
        file = f"serverSetting/{str(ctx.guild.id)}({ctx.guild.name})/karma.json"
        karma = self.load_json(file)
        embed=discord.Embed(
            title=f"Karma of {user.name}: ",
            description=f"> {karma[str(user.id)]['karma'] if karma else "NAN"} Karma"
        )
        
        embed.set_thumbnail(url=user.avatar.url)
        await ctx.send(embed=embed)
            
async def setup(bot):
    await bot.add_cog(Karma(bot))