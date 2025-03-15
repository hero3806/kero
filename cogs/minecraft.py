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
                
    """
    @tasks.loop(seconds=3)
    async def listen_for_mcchat(self):
        \"""Listens to chat from Minecraft and sends it to discord\"""
        try:
            with MCRcon(self.RCON_HOST, self.RCON_PASSWORD, port=self.RCON_PORT) as mcr:
                response = mcr.command("list")
                
                if response:
                    chat_pattern = re.compile(r"<(.+?)> (.+)")
                    for line in response.split("\n"):
                        match = chat_pattern.search(line)
                        if match:
                            player_name, message = match.groups()
                            
                            if line not in self.last_messages:
                                self.last_messages.add(line)
                    
                                channel = self.client.get_channel(1337075848095731865)
                                
                                if channel:
                                    await channel.send(f"**[MC]** {player_name}: {response}")
        except Exception as e:
            logging.error(traceback.format_exc())
    
            
    @listen_for_mcchat.before_loop
    async def before_listen(self):
        await self.client.wait_until_ready()
    """
        
async def setup(bot: commands.Bot):
    await bot.add_cog(Minecraft(bot))