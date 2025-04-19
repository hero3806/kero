import traceback
import discord
import requests
from discord.ext import commands
import imports.rblx_action as rblx

class Roblox(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @commands.command()
    async def roblox(ctx: commands.Context, action: str):
        try:
            requests.post("https://racial-takin-skibidiorg-79711620.koyeb.app/roblox-action", json={"action": action})
            await ctx.send(f"Sent `{action}` to the Roblox world!")
        except Exception as e:
            print(e)
            await ctx.author.dm_channel.send(e)
            print(traceback.format_exc())
            await ctx.author.dm_channel.send(traceback.format_exc())
        

    
async def setup(bot):
    await bot.add_cog(Roblox(bot))