import discord
from main import client
from discord.ext import commands

server1 = 1307621290407886943
server2 = 1307732370333372436
media = 1290777908482412554
message_enabled = True

async def latestMsgFunc(channel: discord.TextChannel):
    latestMsg = await anext(channel.history(limit=1))
    return latestMsg

class ServerComms(commands.Cog):
    def __init__(self, client):
        self.client = client

    @commands.Cog.listener()
    async def on_ready():
        await client.change_presence(activity=discord.Game(name="Skibidi Clicker",))

        channel1 = client.get_channel(server1)
        channel2 = client.get_channel(server2)
        embed=discord.Embed(
            title=":white_check_mark: **Kero** has started!",
            color=discord.Color.green()
        )
        await channel1.send(embed=embed)
        await channel2.send(embed=embed)
        print("Bot Ready!")
        
    @commands.Cog.listener()
    async def on_message(message: str):
        if message.author.bot: return
        if message.author.id == 1145363441524166758:
            await message.delete()
            return
        if message.content.startswith("?"):
            await client.process_commands(message)
            return
        if "https://" in message.content:
            sshit = client.get_channel(media)
            await sshit.send("By: " + "**" + str(message.author) + "**" + "\n\n" + str(message.content))
            await message.delete()
            return
        if "discord.com/channels" in message.content: return
        if "tenor.com" in message.content: return
        if message_enabled:
            if message.channel.id == server2:
                sshit = client.get_channel(server1)
                await sshit.send("**"+message.author.name+"**" + ": "+message.content)
        else:
            sshit = client.get_channel(server2)
            await sshit.send("**"+message.author.name+"**" + ": "+message.content)

        await client.process_commands(message)
        
    @commands.Cog.listener()
    async def on_ready():
        await client.change_presence(activity=discord.Game(name="Skibidi Clicker",))

        channel1 = client.get_channel(server1)
        channel2 = client.get_channel(server2)
        embed=discord.Embed(
            title=":white_check_mark: **Kero** has started!",
            color=discord.Color.green()
        )
        await channel1.send(embed=embed)
        await channel2.send(embed=embed)
        print("Bot Ready!")

    @commands.Command()
    async def toggleOn(ctx):
        await ctx.message.delete()
        global message_enabled
        message_enabled = True
        print("turned to true")
        await ctx.send(embed=discord.Embed(
            title=":white_check_mark: Turned message logging on!",
            color=discord.Color.green()
        ))

    @commands.Command()
    async def toggleOff(ctx):
        await ctx.message.delete()
        global message_enabled
        message_enabled = False
        print("turned to true")
        await ctx.send(embed=discord.Embed(
            title=":x: Turned message logging off!",
            color=discord.Color.red()
        ))
        
    @commands.Command()
    async def react(ctx, emoji: str):
        channel1 = client.get_channel(server1)
        channel2 = client.get_channel(server2)

        if ctx.message.channel.id == server1:
            latestMsg = await latestMsgFunc(channel2)
        elif ctx.message.channel.id == server2:
            latestMsg = await latestMsgFunc(channel1)
    
        for i in emoji:
            await latestMsg.add_reaction(i)