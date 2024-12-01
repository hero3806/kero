import datetime
import os
import random
import discord
from discord.ext import commands

msgdel = {}

class Fun(commands.Cog):
    def __init__(self, client):
        self.client = client
        
    @commands.Cog.listener()
    async def on_message_delete(self, message:discord.Message):
        msgdel[message.guild.id]["msg"] = str(message)
        msgdel[message.guild.id]["author"] = str(message.author.name).replace("#0", "")
        print(msgdel[message.guild.id]["msg"])
        print(msgdel[message.guild.id]["author"])

    @commands.command()
    async def hardcoreCorn(self, ctx):
        img = "https://cdn.openart.ai/stable_diffusion/a702a995268af11ffafbd0477116123f88e98c04_2000x2000.webp"
        embed=discord.Embed(
            title="**get your mind outta the gutter**",
            color=discord.Color.dark_red()
        )
        await ctx.message.delete()
        embed.set_image(url=img)
        await ctx.send(embed=embed)

    @commands.command()
    async def bigBanana(self, ctx):
        img = "https://i.imgur.com/XNUqTjj.jpeg"
        embed=discord.Embed(
            title="you ain't gettin shit",
            color=discord.Color.dark_red()
        )
        await ctx.message.delete()
        embed.set_image(url=img)
        await ctx.send(embed=embed)
        
    @commands.command()
    async def userPfp(self, ctx, member: discord.Member):
        pfpEmbed = discord.Embed(
            title=":white_check_mark: Profile Photo of " + str(member),
            color=discord.Color.green()
        )
        await ctx.message.delete()
        pfpEmbed.set_image(url=member.avatar)
        await ctx.send(embed=pfpEmbed)
        
    @commands.command()
    async def dyk(self, ctx:commands.Context):
        await ctx.message.delete()
        
        try:
            embed=discord.Embed(
                title="**Did you know that you can mute a channel! CRAZY RIGHT???**",
                color=discord.Color.blurple()
            )
            embed.set_image(url="https://i.imgur.com/SOmvEja.png")
            await ctx.send(embed=embed)
        except Exception as e:
            print(e)
            
    @commands.command()
    async def snipe(self, ctx:commands.Context):
        try:
            if msgdel[ctx.guild.id]["msg"] and msgdel[ctx.guild.id]["author"]:
                await ctx.send(f"`get snipped idiot` \n {msgdel[ctx.guild.id]["author"]}: {msgdel[ctx.guild.id]["msg"]}")
                print(msgdel[ctx.guild.id]["msg"])
                print(msgdel[ctx.guild.id]["author"])
            else:
                await ctx.send(":x: **No Message Deleted!**")
                print(msgdel[ctx.guild.id]["msg"])
                print(msgdel[ctx.guild.id]["author"])
        except:
            print(msgdel[ctx.guild.id]["msg"])
            print(msgdel[ctx.guild.id]["author"])
            

    @commands.command()
    async def ooc(self, ctx):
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
            
async def setup(bot):
    await bot.add_cog(Fun(bot))