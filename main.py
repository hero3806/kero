import asyncio
import json
from dotenv import load_dotenv, find_dotenv
import random
import os
from tokenize import String
import discord
from discord.ext import commands
import datetime

load_dotenv('token.env.gitignore')                      #############################################
token = os.environ.get('TOKEN')                         #                                           #
#                                                       #            TOKEN INITIALIZATION           #
intents = discord.Intents.all()                         #############################################



client=commands.Bot(command_prefix='?', intents=intents)

message_enabled = True
server1 = 1307621290407886943
server2 = 1307732370333372436
media = 1290777908482412554

@client.event
async def on_guild_join(guild):
    path = "serverSettings/" + str(guild.id)
    try:
        os.makedirs(path)
        print("Making Directory: " + path)
    except FileExistsError:
        print("Dir already exists!: " + path)
    

@client.event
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

@client.event
async def on_message(message: str):
    if message.author.bot: return
    if message.author.id == 1145363441524166758:
        await message.delete()
        return
    if message.content.startswith("?"):
        await client.process_commands(message)
        return
    if "https://" in message.content:   
        if "discord.com/channels" in message.content: return
        if "tenor.com" in message.content: return
        sshit = client.get_channel(media)
        await sshit.send("By: " + "**" + str(message.author) + "**" + "\n\n" + str(message.content))
        await message.delete()
        return
    if message_enabled:
        if message.channel.id == server2:
            sshit = client.get_channel(server1)
            await sshit.send("**"+message.author.name+"**" + ": "+message.content)
        else:
            sshit = client.get_channel(server2)
            await sshit.send("**"+message.author.name+"**" + ": "+message.content)

    await client.process_commands(message)

@client.command()
async def info(ctx):
    await ctx.send("`Owner: hero!`\n`Tester: botsayswelcome`\n`Lead Developer: hero!`")

@client.command()
async def toggleOn(ctx):
    await ctx.message.delete()
    global message_enabled
    message_enabled = True
    print("turned to true")
    await ctx.send(embed=discord.Embed(
        title=":white_check_mark: Turned message logging on!",
        color=discord.Color.green()
    ))

@client.command()
async def hardcoreCorn(ctx):
    img = "https://cdn.openart.ai/stable_diffusion/a702a995268af11ffafbd0477116123f88e98c04_2000x2000.webp"
    embed=discord.Embed(
        title="**get your mind outta the gutter**",
        color=discord.Color.dark_red()
    )
    embed.set_image(url=img)
    await ctx.send(embed=embed)

@client.command()
async def bigBanana(ctx):
    img = "https://i.imgur.com/XNUqTjj.jpeg"
    embed=discord.Embed(
        title="you ain't gettin shit",
        color=discord.Color.dark_red()
    )
    embed.set_image(url=img)
    await ctx.send(embed=embed)


@client.command()
async def toggleOff(ctx):
    await ctx.message.delete()
    global message_enabled
    message_enabled = False
    print("turned to true")
    await ctx.send(embed=discord.Embed(
        title=":x: Turned message logging off!",
        color=discord.Color.red()
    ))

async def latestMsgFunc(channel: discord.TextChannel):
    latestMsg = await anext(channel.history(limit=1))
    return latestMsg

@client.command()
async def react(ctx, emoji: str):
    channel1 = client.get_channel(server1)
    channel2 = client.get_channel(server2)

    if ctx.message.channel.id == server1:
        latestMsg = await latestMsgFunc(channel2)
    elif ctx.message.channel.id == server2:
        latestMsg = await latestMsgFunc(channel1)
    
    for i in emoji:
        await latestMsg.add_reaction(i)


@client.command()
async def game(ctx):
    await ctx.send("<https://github.com/hero3806/skibidi-clicker>")

@client.command()
async def userPfp(ctx,member: discord.Member):
    pfpEmbed = discord.Embed(
        title=":white_check_mark: Profile Photo of " + str(member),
        color=discord.Color.green()
    )
    pfpEmbed.set_image(url=member.avatar)
    await ctx.send(embed=pfpEmbed)

@client.command()
async def ooc(ctx):
    now = datetime.datetime.now(datetime.UTC)

    msgs = []

    async for message in ctx.channel.history(limit=100):
        if (now - message.created_at).total_seconds() <= 600:
            if message.author.bot: continue
            msgs.append(message)

    if msgs:
        random_msg = random.choice(msgs)
        await ctx.message.delete()
        await ctx.send(f"`Here's the OUT OF CONTEXT message: ` {random_msg.jump_url}")
    else:
        await ctx.end("NO MESSAGES")

@client.command()
async def chatRevive(ctx, time:int, isActivated:bool):
    await ctx.message.delete()
    if isActivated:
        await ctx.send(embed=discord.Embed(
            title=":white_check_mark: Chat Reviving Activated!",
            color=discord.Color.green()
        ))
    else:
        await ctx.send(embed=discord.Embed(
            title=":x: Chat Reviving has been set to False!",
            color=discord.Color.red()
        ))

    channel = ctx.channel
    while isActivated:
        async for message in channel.history(limit = 1):
            past_message = message.created_at
        await asyncio.sleep(time)
        async for message in channel.history(limit = 1):
            new_message = message.created_at
        if past_message == new_message:
            channel = client.get_channel(1290743571594346509)
            await channel.send("<@&1291141108407210066> ITS WAKEY WAKEY TIME")


client.run(token)