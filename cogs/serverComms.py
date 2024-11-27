import asyncio
import discord
from discord.ext import commands

server1notreal = 1307621290407886943 # BOT TEST
server2notreal = 1307732370333372436 # RISHYS BASEMENT
media = 1290777908482412554

servers = {}

async def latestMsgFunc(self, channel: discord.TextChannel):
    latestMsg = await anext(channel.history(limit=1))
    return latestMsg

class ServerComms(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        await self.client.change_presence(activity=discord.Game(name="Skibidi Clicker",))

        channel1 = self.client.get_channel(server1notreal)
        channel2 = self.client.get_channel(server2notreal)
        for guild in self.client.guilds:
            servers[str(guild.id)] = {"search": False, "channel": None, "server": None}
            
        embed=discord.Embed(
            title=":white_check_mark: **Kero** has started!",
            color=discord.Color.green()
        )
        await channel1.send(embed=embed)
        await channel2.send(embed=embed)
        print("Bot Ready!")
        
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or not message.guild: return

        guild_id = str(message.guild.id)

        if guild_id in servers and servers[guild_id]["server"]:
            target_server_id = servers[guild_id]["server"]
            target_channel_id = servers[target_server_id]["channel"]

            if target_channel_id:
                target_channel = self.client.get_channel(target_channel_id)

                if target_channel:
                    if message.content.startswith("?"):
                        await self.client.process_commands(message)
                    else:
                        await target_channel.send(f"**{message.author.name}**: {message.content}")


        if message.content.startswith("?"):
            await self.client.process_commands(message)
        if "https://" in message.content and not "discord.com/channels" in message.content and not "tenor.com" in message.content and not "cdn.discordapp.com/emojis" in message.content and not "discord.gg" in message.content:
            sshit = self.client.get_channel(media)
            await sshit.send("By: " + "**" + str(message.author) + "**" + "\n\n" + str(message.content))
            await message.delete()
            return
        
    @commands.command()
    async def stop(self, ctx: discord.Message):
        await ctx.message.delete()
        servers[servers[str(ctx.guild.id)]]["server"] = None
        servers[servers[str(ctx.guild.id)]]["channel"] = None
        servers[str(ctx.guild.id)]["server"] = None
        servers[str(ctx.guild.id)]["channel"] = None
        
        await ctx.send(embed=discord.Embed(
            title=":x: **Communication Stopped!**",
            color=discord.Color.red()
        ))
        
    @commands.command()
    async def queue(self, ctx:discord.Message):
        await ctx.message.delete()
        servers[str(ctx.guild.id)]["search"] = True
        msg = await ctx.send(embed=discord.Embed(
            title="<a:loading:1310531184618639381> Finding a server...",
            color=discord.Color.dark_grey()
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
                        
                        print(f"server 1's server id: {servers[str(ctx.guild.id)]["server"]}")
                        print(f"server 2's server id: {servers[server_id]["server"]}")
                        print(f"server 1's channel id: {servers[str(ctx.guild.id)]["channel"]}")
                        print(f"server 2's channel id: {servers[server_id]["channel"]}")
                        await msg.edit(embed=discord.Embed(
                            title=":white_check_mark: **SERVER FOUND!**",
                            color=discord.Color.green()
                        ))
                        return

                await asyncio.sleep(0.1)

        try:
            await asyncio.wait_for(serverFind(), timeout=30)
        except asyncio.TimeoutError:
            await msg.edit(embed=discord.Embed(
                title=":x: **Timed Out! No server found.**",
                color=discord.Color.brand_red()
            ))
        finally:
            servers[str(ctx.guild.id)]["search"] = False

            
async def setup(bot):
    await bot.add_cog(ServerComms(bot))