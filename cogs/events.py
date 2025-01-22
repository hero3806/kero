import asyncio
import random
import discord
from discord.ext import commands, tasks
from custom_extensions.jsonloaders import JSON

class Events(commands.Cog):
    def __init__(self, client:commands.Bot):
        self.client = client
        
    @commands.command()
    async def set_event_channel(self, ctx:commands.Context):
        guild = ctx.guild
        guild_id = str(guild.id)
        
        channel_id = str(ctx.channel.id)
        
        file=f"serverSetting/{guild_id}({guild.name})/event.json"
        
        channel = {"channel": str(channel_id)}
        
        JSON.dump_json(file, channel)
        
        await ctx.send(":white_check_mark: Successfully set event channel!")
        
    @tasks.loop(hours=1)
    async def hourly_event(self):
        trivia = [ # Questions
            ("What is Ant's real name? (Only the first name)", "anas"),
            ("Who was the person behind the very real image 'I FUCKING HATE NI-'?", "bot"),
            ("What is anon's fuck toy name?", "caoimhe"),
            ("Who is the most blocked person in the server?", "ant")
        ]
        
        question, answer = random.choice(trivia)
        
        embed = discord.Embed(
            title="❓ Trivia Time!",
            description="**YOU HAVE __10 SECONDS__TO GUESS THE ANSWER!**",
            color=discord.Color.green()
        )
        
        embed.set_footer("Simply type out the answer in chat and the bot will detect it! \n Answer is NOT case sensitive!")
        
        embed.add_field(name="Question:", value=f"> {question}")
        
        for guild in self.client.guilds:
            guild_id = str(guild.id)
            file = f"serverSetting/{guild_id}({guild.name})/event.json"
            
            channel_data = JSON.load_json(file)
            if 'channel' in channel_data:
                channel_id = int(channel_data['channel'])
                self.question_channel = self.client.get_channel(channel_id)
                
                if self.question_channel:
                    await self.question_channel.send(content="<@&1291141108407210066>",embed=embed)
                    
                    self.answer = answer
                    await self.answerfind()
                    
                    
    async def answerfind(self):
        def check(message: discord.Message):
            return message.channel == self.question_channel and message.author != self.client.user
        
        try:
            message = await self.client.wait_for('message', timeout=10.0, check=check)
            
            if message.content.lower() == self.answer.lower():
                
                await self.question_channel.send(f"{message.author.mention} has got the CORRECT ANSWER!")
                
        except asyncio.TimeoutError:
            await self.question_channel.send(f"**TIMES UP!** \n Answer: {self.answer}")
            
        self.answer = None
        self.question_channel = None
                    
    @hourly_event.before_loop
    async def before_hourly_message(self):
        """Ensure the bot is ready before starting the task"""
        await self.client.wait_until_ready()
        
        
        
async def setup(bot:commands.Bot):
    await bot.add_cog(Events(bot))