import traceback
import discord
import requests
from discord.ext import commands
import os

LINK = os.getenv('RBLX_API')

class Roblox(commands.Cog):
    def __init__(self, client):
        self.client = client
        self.LINK = LINK
        
    @commands.command()
    async def roblox(self, ctx: commands.Context, action: str):
        print("im being called hopefully..")
        try:
            print("Going to post the action!")
            JSON = {
                "values": {
                    "action": action,
                    "user": str(ctx.author.name)
                }
            }
            
            requests.post(f"{self.LINK}/roblox-action", json=JSON)
            await ctx.send(f"Sent `{action}` to the Roblox world!")
        except Exception as e:
            print(e)
            await ctx.author.dm_channel.send(e)
            print(traceback.format_exc())
            await ctx.author.dm_channel.send(traceback.format_exc())
        
        
    
async def setup(bot):
    await bot.add_cog(Roblox(bot))