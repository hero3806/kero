import logging
import re
import traceback
import discord
from discord.ext import commands
from discord.ext import tasks
from mcrcon import MCRcon

class Minecraft(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        self.RCON_HOST = "skibidirishy.falixsrv.me"
        self.RCON_PORT = 11710
        self.RCON_PASSWORD = "borislikeskids"
        self.last_messages = set()
    
    @commands.Cog.listener()
    async def on_message(self, message:discord.Message):
        if message.channel.id == 1337075848095731865:
            print("Sending Message...")
            try:
                with MCRcon(self.RCON_HOST, self.RCON_PASSWORD, port=self.RCON_PORT) as mcr:
                    mcr.command(f"say §b[Discord]§r {message.author.display_name} -> {message.content}")
                    print("Sent Message!")
            except Exception as e:
                print("An Error Occured!")
                logging.error(traceback.format_exc())
                
    @commands.command()
    async def mc(self, ctx:commands.Context,*, command):
        if ctx.author.id in [725371378517147668, 974348956010151976, 1056240281911042048, 706824237947682917, 1072157363345297448]:
            with MCRcon(self.RCON_HOST, self.RCON_PASSWORD, port=self.RCON_PORT) as mcr:
                mcr.command(command)
        
async def setup(bot: commands.Bot):
    await bot.add_cog(Minecraft(bot))