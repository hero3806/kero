import asyncio

import discord
import re
from discord.ext import commands

from structs.messages import Messages


class Utility(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    def parse_time(self, time: str):
        pattern = re.compile(r"^(\d+)([smhd])$")
        
        match = pattern.match(time)
        
        if time.isdigit():
            return int(time)

        
        if match:
            time = int(match.group(1))
            mode = match.group(2)
            
            match mode:
                
                case "s": # seconds
                    return time
                case "m": # minutes
                    return time*60
                case "h": # hours
                    return time*3600
                case "d": # days
                    return time*3600*24
                
        return None
    
    def parse_args(self, args: str):
        return args.split(",")
        
    @commands.command()
    async def vc(self, ctx: commands.Context, mode: str,*, args:str):
        
        args_list = self.parse_args(args)
        if mode == "create":
            category = ctx.channel.category
            
            if category:
                vc = await category.create_voice_channel(f"{args_list[1]} [{ctx.author.display_name}]") # args_list[1] = name
            else:
                vc = await ctx.guild.create_voice_channel(f"{args_list[1]} [{ctx.author.display_name}]")
            
            time = self.parse_time(args_list[0]) # args_list[0] = time
            if not time:
                await ctx.send(embed=Messages.error("Time is invalid.", "Please try again with the valid formats:\n- s (seconds), m (minutes), h (hours), d (days)."))
                return
            
            await ctx.send(embed=Messages.success("created vc.", f"VC will expire in: `{args_list[0]}`"))
            await asyncio.sleep(time)
            
            await vc.delete()
            
            
            

async def setup(bot: commands.Bot):
    await bot.add_cog(Utility(bot))
    