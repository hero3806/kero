import discord
from discord.ext import commands
import datetime

class SmashOrPass(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        
    @commands.hybrid_command(name="smashorpass", description="Input your smash or pass images!")
    async def smashorpass(self, ctx:commands.Context, attachment: discord.Attachment = None):
        async with ctx.channel.typing():
            
            if not attachment and ctx.message.attachments:
                attachment = ctx.message.attachments[0]
                
            if not attachment:
                await ctx.send(embed=discord.Embed(
                    title="<:x1:1352897564625862656> Not a vaid attachment!",
                    description="No attachment found in the message or in the app command.",
                    color=discord.Color.red()
                ), ephemeral=True)
                return
            
            CHANNEL = ctx.guild.get_channel(1383728718903640106)
            
            EMBED=discord.Embed(
                title=":peach: SMASH OR PASS?",
                description="<:tick:1352674451099095180> -> SMASH\n<:x1:1352897564625862656> -> PASS",
                color=discord.Color.from_rgb(224, 200, 255)
            )
            
            EMBED.set_image(url=attachment.url)
            EMBED.timestamp = datetime.datetime.now(datetime.timezone.utc)
            
            msg = await CHANNEL.send(embed=EMBED)
            
            await msg.add_reaction("<:tick:1352674451099095180>")
            await msg.add_reaction("<:x1:1352897564625862656>")
            
            await ctx.send(f"Sent Attachment to {msg.jump_url}")
        
async def setup(bot: commands.Bot):
    await bot.add_cog(SmashOrPass(bot))