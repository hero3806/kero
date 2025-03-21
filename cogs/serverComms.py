import asyncio
from builtins import anext
from collections import defaultdict
import json
import logging
import os
import discord
from discord.ext import commands
from discord.ext import tasks

server1notreal = 1307621290407886943 # BOT TEST
server2notreal = 1307732370333372436 # RISHYS BASEMENT
media = 1290777908482412554

servers = {}

async def latestMsgFunc(self, channel: discord.TextChannel):
    latestMsg = await anext(channel.history(limit=1))
    return latestMsg

class ServerComms(commands.Cog):
    """Cross-server communication"""
    def __init__(self, client: commands.Bot):
        self.client = client
        self.channel = defaultdict(list)
        
    def load_json(self, file):
        os.makedirs(os.path.dirname(file), exist_ok=True)
        
        try:
            if os.path.exists(file):
                with open(file, 'r', encoding='utf8') as f:
                    counts = json.load(f)
            else:
                counts = {}
        except json.JSONDecodeError:
            counts = {}
            
        return counts
    
    def dump_json(self, file, dict):
        with open(file, "w", encoding="utf8") as f:
            json.dump(dict, f, sort_keys=True, indent=4, ensure_ascii=False)

    @commands.Cog.listener()
    async def on_ready(self):
        await self.client.change_presence(activity=discord.Game(name="| $help, $play (url/name)"), status=discord.Status.dnd)

        channel1 = self.client.get_channel(server1notreal)
        channel2 = self.client.get_channel(server2notreal)
        for guild in self.client.guilds:
            servers[str(guild.id)] = {"search": False, "channel": None, "server": None}
            
        embed=discord.Embed(
            title=":white_check_mark: **Kero** has started!",
            description="**MY PREFIX IS \"$\" FFS**",
            color=discord.Colour.green()
        )
        await channel1.send(embed=embed)
        await channel2.send(embed=embed)
        
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild:
            TICKET_TOOL=557628352828014614
            POKETWO=716390085896962058
            if (message.author.id == POKETWO) and not message.channel.id == 1315041128549974177:
                await message.delete()
            return
        
        guild = message.guild
        guild_id = str(guild.id)
        file=f"serverSetting/{guild_id}({guild.name})/chatrevival.json"
        channel=self.load_json(file)
        
        if message.channel.id == channel[guild_id]:
            if "<@&1291141108407210066>" not in message.content:
                await message.delete()
        
        try:
            if any(keyword in message.content.lower() for keyword in [
                "pedophile", "underage sex", "underage",
                "rape", "kid", "diddy",
                "pedo", "drake", "boris",
                "brios", "borsi", ""]) or int(message.content) < 15:                            # ENABLE THIS WHEN BORIS IS VERY ANNOYING
                chnl = self.client.get_channel(message.channel.id)
                await chnl.send("<@1271890618250956831> MENTIONED! CATCH THIS PEDOPHILE")
        except Exception as e:
            print(e)

        guild_id = str(message.guild.id)

        if guild_id in servers and servers[guild_id]["server"]:
            if message.channel.id == servers[guild_id]["channel"]:
                target_server_id = servers[guild_id]["server"]
                target_channel_id = servers[target_server_id]["channel"]

                if target_channel_id:
                    target_channel = self.client.get_channel(target_channel_id)

                    if target_channel:
                        if message.content.startswith("?"):
                            await self.client.process_commands(message)
                        else:
                            await target_channel.send(f"**{message.author.name}**: {message.content}")
            else:
                return

        '''
        if ("https://" in message.content and not 
            "discord.com/channels" in message.content and not 
            "tenor.com" in message.content and not 
            "cdn.discordapp.com/emojis" in message.content and not 
            "discord.gg" in message.content
            ):
            
            sshit = self.client.get_channel(media)
            await sshit.send("By: " + "**" + str(message.author) + "**" + "\n\n" + str(message.content))
            await message.delete()
            return
        '''
        
    @commands.command()
    async def setchatrevival(self,ctx:commands.Context):
        guild = ctx.guild
        guild_id = str(guild.id)
        channel_id = ctx.channel.id
        
        file=f"serverSetting/{guild_id}({guild.name})/chatrevival.json"
        channel=self.load_json(file)
        
        channel={guild_id: channel_id}
        self.dump_json(file,channel)
        
        await ctx.send(embed=discord.Embed(
            description=":white_check_mark: Successfully set Chat Revival Channel!",
            color=discord.Color.green()
        ))
        
        
    @commands.command()
    async def stopCom(self, ctx: discord.Message):
        """Stop communication from the paired server"""
        try:
            await ctx.message.delete()
            await ctx.send(embed=discord.Embed(
                title=":x: **Communication Stopped!**",
                description="**Use the \"?queue\" command to pair up with some other server!**",
                color=discord.Colour.red()
            ))
            
            linked_id = servers[str(ctx.guild.id)]["server"]
            
            if linked_id:
                linked_channel_id = servers[linked_id]["channel"]
                linked_channel = self.client.get_channel(linked_channel_id)
                if linked_channel:
                    await linked_channel.send(embed=discord.Embed(
                        title=":x: **The Paired Up Server has Stopped Communication!**",
                        description="**Use the \"?queue\" command to pair up with some other server!**",
                        color=discord.Colour.red()
                    ))
            
            print(f"Server 1 ID: {ctx.guild.id}, Linked server ID: {linked_id}")
            if linked_id:
                print(f"Server 1's Channel ID {servers[str(ctx.guild.id)]["channel"]}")
                print(f"Server 2's Channel ID {servers[linked_id]["channel"]}")
                
            if linked_id:
                servers[linked_id]["server"] = None
                servers[linked_id]["channel"] = None
            servers[str(ctx.guild.id)]["server"] = None
            servers[str(ctx.guild.id)]["channel"] = None
        except Exception as e:
            logging.error(f"ERROR IN COMMAND {e}")
        
        
    @commands.command()
    async def queueCom(self, ctx:discord.Message):
        """Queue up and find a server to talk to."""
        await ctx.message.delete()
        servers[str(ctx.guild.id)]["search"] = True
        msg = await ctx.send(embed=discord.Embed(
            title="<a:loading:1310531184618639381> Finding a server...",
            color=discord.Colour.dark_grey()
        ))

        async def serverFind():
            while True:
                for server_id, server_data in servers.items():
                    if (
                        server_data["search"] and
                        server_id != str(ctx.guild.id) and
                        server_data["channel"] is None
                    ):
                        await asyncio.sleep(0.5)
                        
                        servers[str(ctx.guild.id)]["server"] = server_id # server 1 saves server 2's guild ID
                        servers[str(ctx.guild.id)]["channel"] = ctx.channel.id # server 1 saves server 2's channel id
                        servers[server_id]["server"] = str(ctx.guild.id)
                        
                        await msg.edit(embed=discord.Embed(
                            title=":white_check_mark: **SERVER FOUND!**",
                            color=discord.Colour.green()
                        ))
                        return

                await asyncio.sleep(0.1)

        try:
            await asyncio.wait_for(serverFind(), timeout=30)
        except asyncio.TimeoutError:
            await msg.edit(embed=discord.Embed(
                title=":x: **Timed Out! No server found.**",
                color=discord.Colour.brand_red()
            ))
        finally:
            servers[str(ctx.guild.id)]["search"] = False

            
async def setup(bot):
    await bot.add_cog(ServerComms(bot))