import discord
from discord.ext import commands

server1 = 1307621290407886943 # BOT TEST
server2 = 1307732370333372436 # RISHYS BASEMENT
media = 1290777908482412554
message_enabled = True

async def latestMsgFunc(self, channel: discord.TextChannel):
    latestMsg = await anext(channel.history(limit=1))
    return latestMsg

class ServerComms(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_ready(self):
        await self.client.change_presence(activity=discord.Game(name="Skibidi Clicker",))

        channel1 = self.client.get_channel(server1)
        channel2 = self.client.get_channel(server2)
        embed=discord.Embed(
            title=":white_check_mark: **Kero** has started!",
            color=discord.Color.green()
        )
        await channel1.send(embed=embed)
        await channel2.send(embed=embed)
        print("Bot Ready!")
        
    @commands.Cog.listener()
    async def on_message(self, message: str):
        if message.author.bot: return
        if message.author.id == 1145363441524166758:
            await message.delete()
            return
        if message.content.startswith("?"):
            await self.client.process_commands(message)
            return
        if "https://" in message.content and not "discord.com/channels" in message.content and not "tenor.com" in message.content and not "cdn.discordapp.com/emojis" in message.content:
            sshit = self.client.get_channel(media)
            await sshit.send("By: " + "**" + str(message.author) + "**" + "\n\n" + str(message.content))
            await message.delete()
            return
        if message_enabled:
            if message.channel.id == server2:
                sshit = self.client.get_channel(server1)
                await sshit.send("**"+message.author.name+"**" + ": "+message.content)
            elif message.channel.id == server1:
                sshit = self.client.get_channel(server2)
                await sshit.send("**"+message.author.name+"**" + ": "+message.content)

        await self.client.process_commands(message)

    @commands.command()
    async def toggleOn(self, ctx):
        await ctx.message.delete()
        global message_enabled
        message_enabled = True
        print("turned to true")
        await ctx.send(embed=discord.Embed(
            title=":white_check_mark: Turned message logging on!",
            color=discord.Color.green()
        ))

    @commands.command()
    async def toggleOff(self, ctx):
        await ctx.message.delete()
        global message_enabled
        message_enabled = False
        print("turned to true")
        await ctx.send(embed=discord.Embed(
            title=":x: Turned message logging off!",
            color=discord.Color.red()
        ))
        
    @commands.command()
    async def react(self, ctx, emoji: str):
        channel1 = self.client.get_channel(server1)
        channel2 = self.client.get_channel(server2)

        if ctx.message.channel.id == server1:
            latestMsg = await latestMsgFunc(channel2)
        elif ctx.message.channel.id == server2:
            latestMsg = await latestMsgFunc(channel1)
    
        for i in emoji:
            await latestMsg.add_reaction(i)
            
async def setup(bot):
    await bot.add_cog(ServerComms(bot))