import datetime
import discord
from discord.ext import commands
from imports.jsonloaders import JSON

class Suggestions(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    @commands.has_permissions(manage_guild=True)
    @commands.command()
    async def suggestions_channel(self, ctx:commands.Context):
        async with ctx.channel.typing():
            guild_id = str(ctx.guild.id)
            file = f"serverSetting/{guild_id}/channels.json"
            
            # Load Suggestions Channel JSON
            channelJSON = await JSON.load_json(file)
            
            if guild_id not in channelJSON:
                channelJSON[guild_id] = {
                    "suggestions": ctx.channel.id,
                    "suggestion_count": 0
                }
            elif "suggestion_count" not in channelJSON[guild_id]:
                channelJSON[guild_id]["suggestion_count"] = 0
                
            # Dump JSON
            await JSON.dump_json(file, channelJSON)
                
            embed = discord.Embed(
                description=f"## <:tick:1352674451099095180> Successfully set Suggestions Channel!\n Channel: `#{ctx.channel.name}`",
                color=discord.Color.green()
            )
            
            await ctx.send(embed=embed)
        
    @commands.command(name="suggest", aliases=["sug"])
    async def suggest(self, ctx:commands.Context,*,suggestion:str):
        
        async with ctx.channel.typing():
            await ctx.message.delete()
            
            blacklist = [
                "rape", "sex", "porn", "pron", "rap", "smex", "seggz", "pronhub"
            ]
            
            if any(word in ctx.message.content.lower() for word in blacklist):
                await ctx.send(f"<:x1:1352897564625862656> This word is not allowed!")
                return
            
            guild_id = str(ctx.guild.id)
            file = f"serverSetting/{guild_id}/channels.json"
            
            # Load Suggestions Channel JSON
            channelJSON = await JSON.load_json(file)
            
            if not channelJSON[guild_id]["suggestions"]:
                await ctx.send(f"<:x1:1352897564625862656> No Suggestions Channel set in `{ctx.guild.name}`")
                return

            channel_id = channelJSON[guild_id]["suggestions"]
            index = channelJSON[guild_id]["suggestion_count"]
            
            index += 1
            
            channelJSON[guild_id]["suggestion_count"] = index
            
            embed = discord.Embed(
                title=f"Suggestion #{index}",
                description=suggestion,
                color=discord.Color.from_rgb(224, 200, 255)
            )
            
            embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
            embed.set_author(
                name=ctx.author.name,
                icon_url=ctx.author.avatar.url
            )
            embed.set_footer(
                text="React on the below emojis!"
            )
            
            await ctx.send("Your Suggestion has been recorded")
            
            channel = ctx.guild.get_channel(channel_id)
            
            msg = await channel.send(embed=embed)
            
            await JSON.dump_json(file, channelJSON)
            
            try:
                tick = discord.utils.get(self.client.emojis, name="tick")
                x1 = discord.utils.get(self.client.emojis, name="x1")
                await msg.add_reaction(tick if tick else "✅")
                await msg.add_reaction(x1 if x1 else "❌")
            except Exception as e:
                print(e)
                await msg.add_reaction("✅")
                await msg.add_reaction("❌")

async def setup(bot):
    await bot.add_cog(Suggestions(bot))