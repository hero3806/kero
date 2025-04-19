import discord
import requests
from discord.ext import commands
import imports.rblx_action as rblx

class Roblox(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @commands.command()
    async def roblox(ctx: commands.Context, action: str):
        requests.post("https://racial-takin-skibidiorg-79711620.koyeb.app/roblox-action", json={"action": action})
        await ctx.send(f"Sent `{action}` to the Roblox world!")
        

    
async def setup(bot):
    await bot.add_cog(Roblox(bot))