import difflib
import random
import aiohttp
import discord
from discord.ext import commands
from spellchecker import SpellChecker

class Insults(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
        
    async def get_insult(self):
        async with aiohttp.ClientSession() as session:
            async with session.get("https://evilinsult.com/generate_insult.php?lang=en&type=json") as resp:
                if resp.status != 200:
                    return "couldn't cook up a fire insult gng, mb"
                
                data = await resp.json()
                insult = data.get("insult", "ur not skibidi w insult")
                
                banned_words = ["christian", "muslim", "jew", "god", "jesus", "christian", "faggot", "blasmephy", "christianity", "christ", "antichrist"]
                if any(word in insult.lower() for word in banned_words):
                    insult = "ur lucky that the insult was too offensive for meh"
                    
                insult = insult.replace("&quot;", "\"")
        
        return insult
    
    async def get_compliment(self):
        async with aiohttp.ClientSession() as session:
            async with session.get("https://compliments-api.vercel.app/random") as resp:
                if resp.status != 200:
                    return "Couldn't find a compliment right now"
                
                data = await resp.json()
                compliment = data.get("compliment", "i hope you find someone special in your life")
                
        return compliment
    
    def has_bad_spelling(self, text: str):
        if text.startswith("$"): return False
        slang_whitelist = {
            "lol", "lmao", "lmfao", 
            "brb", "omg", "idk",
            "btw", "smh", "tbh",
            "irl", "yo", "bruh",
            "sus", "nah", "yolo",
            "thx", "pls", "plz",
            "sybau", "stfu", "syfm",
            "tf", "wat", "wt", "dafuq",
            "dumbarse", "dumbass"
        }
        
        words = [word for word in text.split() if word.lower() not in slang_whitelist]
        spell = SpellChecker()
        misspelled = spell.unknown(words)

        # Consider it "awful spelling" if too many words are wrong
        return len(misspelled) >= 3 or len(misspelled) > len(words) // 2
    
    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot: return
        
        def is_user_boris():
            return (message.author.id == 1271890618250956831)
        
        chance = 0.069 if is_user_boris() else 0.01
        
        if random.random() < chance:
            insult = await self.get_insult()
            
            await message.reply(insult)
            
        if self.has_bad_spelling(message.content):
            await message.reply("tf did u even type :sob:", mention_author=False)
            
        # if terrible command naming
        prefix = "$"
        if message.content.startswith(prefix):
            all_commands = []
            for cmd in self.client.commands:
                all_commands.append(cmd.name)
                all_commands.extend(cmd.aliases)
                
            cmd_invoked = message.content[len(prefix):].split()[0]
            if cmd_invoked not in all_commands:
                close_matches = difflib.get_close_matches(cmd_invoked, all_commands, n=1, cutoff=0.6)
                if close_matches:
                    await message.reply(f'"{message.content.removeprefix("$")}" 🥀💔', mention_author=False)
    
    @commands.command(name="compliment", aliases=["comp"])
    async def compliment(self, ctx:commands.Context):
        replying_to = ctx.message.reference.resolved
        
        if not replying_to:
            await ctx.send("ur beautiful")
            return
        
        await ctx.message.delete()
        
        comp = await self.get_compliment()
        
        await replying_to.reply(comp)
        
    @commands.command()
    async def insult(self, ctx:commands.Context):
        replying_to = ctx.message.reference.resolved
        
        if not replying_to:
            await ctx.send("if you wanna insult, do it right cuh")
            return
        
        await ctx.message.delete()
        
        insult = await self.get_insult()
        
        await replying_to.reply(insult)
        
async def setup(bot):
    await bot.add_cog(Insults(bot))