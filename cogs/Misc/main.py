import random

import discord
from discord import app_commands
from discord.ext import commands

from google.transliteration import transliterate_word

from structs import enum
from structs.UI.Containers.confirmation import Confirmation
from structs.json import JSON
from structs.emojis import Emojis

class Misc(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client
    
    @commands.command()
    async def say(self, ctx: commands.Context,*, msg:str):
        await ctx.message.delete()
        await ctx.send(msg)
        
    @commands.command()
    async def height(self, ctx:commands.Context, user:discord.Member):
        foot = random.randint(1,7)
        inches = random.randint(0,11)
        
        if user.name == self.client.user.name:
            await ctx.send(f"`{user.display_name}` is 12\'11")
            return
            
        if foot == 6 and inches == 7:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/sixseven-six-seven-six-seve-67-gif-14143337669032958349)\n## SIX SEVENNNNNNNNNNNNNNNNNNNNNN")
            return
        elif foot == 6 and inches == 9:
            await ctx.send(f"`{user.display_name}` is {foot}\'{inches}[.](https://tenor.com/view/kiss-love-making-sex-gif-7161439495229090820)\n## 6969696969")
            return
        
        await ctx.send(f"`{user.display_name}` is {foot}\'{inches}")
        
    # for the funnies #2
    @commands.hybrid_command()
    async def dyk2(self, ctx:commands.Context):
        
        embed = discord.Embed(
            title="Did you know you can kick a person! CRAZY RIGHT?!?",
            color=discord.Color.blurple()
        )
        embed.set_image(url="https://i.ibb.co/F4Dnmb5h/Screenshot-2026-04-02-at-5-59-34-PM.png")
        
        await ctx.send(embed=embed)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="say",
        description="Say ANYTHING (this is false!)"
    )
    async def say(self, inter: discord.Interaction, message: str):
        await inter.response.send_message(message)
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="offend",
        description="sneakily offend someone"
    )
    async def offend(self, inter:discord.Interaction, user: discord.User):
        language_codes = JSON("resources/json/lang_codes.json")
        offensive_words = JSON("resources/json/offensive_words.json")
        
        language_data = language_codes.json
        offensive_words_data = offensive_words.json["slurs"]
        
        lang_selection = random.choice(language_data)
        word_selection = random.choice(offensive_words_data)
        
        transliterated = transliterate_word(word_selection, lang_selection["code"])[0]
        
        await inter.response.send_message(f"{user.mention} ur a fuckign {transliterated}\n||Language: {lang_selection["name"]}||")
        
        
    
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="marry",
        description="Marry someone and grow a family. Use the family tree command to see your legacy!"
    )
    async def marry(self, inter: discord.Interaction, user: discord.User):
        
        async def accept(button : discord.ui.Button, accept_inter: discord.Interaction):
            try:
                if accept_inter.user.id != user.id: 
                    await accept_inter.response.send_message("You cannot interact with this prompt!", ephemeral=True)
                    return
                
                container : Confirmation = button.parent.parent
                
                container.title.content = f"## {user.name} & {inter.user} are now officially married! :ring: :heart_eyes_cat:"
                container.description.content = "||anything but talking to someone irl||"
                container.image.clear_items().add_item(media="https://static2.klipy.com/ii/f87f46a2c5aeaeed4c68910815f73eaf/b3/1a/3X1ObNPY.gif")
                container.remove_item(container.action_row)
                
                await accept_inter.response.edit_message(view=button.view)
            except Exception as e:
                print(e)
        
        async def deny(button : discord.ui.Button, deny_inter: discord.Interaction):
            if deny_inter.user.id != user.id: 
                await deny_inter.response.send_message("You cannot interact with this prompt!", ephemeral=True)
                return
            
            container : Confirmation = button.parent.parent
            
            container.title.content = f"## {user.name} has rejected {inter.user}."
            container.description.content = "||cry lil vro||"
            container.image.clear_items().add_item(media="https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/67/a3/5VdYyDiAoHfAN2O.gif")
            container.remove_item(container.action_row)
            
            await deny_inter.response.edit_message(view=button.view)
        
        proposal_confirmation = Confirmation(f":ring: {inter.user.display_name} is proposing to {user.display_name}! :heart_on_fire:", accept, deny, desc="Will they accept? :eyes: ",image_url="https://static2.klipy.com/ii/4493325008d34b7bf8cd6813cd5c1619/7c/eb/ZsEOOGvc1VGEP1X.gif")
        
        view = discord.ui.LayoutView().add_item(proposal_confirmation)
        
        await inter.response.send_message(view=view)

    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="soulmate",
        description="Calculates* your dream soulmate!"
    )
    async def soulmate(self, inter: discord.Interaction):
        
        gender = random.choice(["Male", "Female", "Non-Binary", "Transgender"])
        height = random.randint(20, 300)
        weight = random.randint(10, 500)
        job = random.choice(["Influencer", "Onlyfans Star", "Pornstar", "Doctor", "YouTuber", "Lawyer", "Director", "Business", "Housewife/husband", "Politician", "Singer", "Artist", "Movie Star", "Motivation Speaker", "Streamer", "Financer", "Criminal", "Unemployed", "Writer", "Author"])
        nationality = random.choice(["Afghanistan","Albania","Algeria","Andorra","Angola","Anguilla","Antigua & Barbuda","Argentina","Armenia","Aruba","Australia","Austria","Azerbaijan","Bahamas","Bahrain","Bangladesh","Barbados","Belarus","Belgium","Belize","Benin","Bermuda","Bhutan","Bolivia","Bosnia & Herzegovina","Botswana","Brazil","British Virgin Islands","Brunei","Bulgaria","Burkina Faso","Burundi","Cambodia","Cameroon","Cape Verde","Cayman Islands","Chad","Chile","China","Colombia","Congo","Cook Islands","Costa Rica","Cote D Ivoire","Croatia","Cruise Ship","Cuba","Cyprus","Czech Republic","Denmark","Djibouti","Dominica","Dominican Republic","Ecuador","Egypt","El Salvador","Equatorial Guinea","Estonia","Ethiopia","Falkland Islands","Faroe Islands","Fiji","Finland","France","French Polynesia","French West Indies","Gabon","Gambia","Georgia","Germany","Ghana","Gibraltar","Greece","Greenland","Grenada","Guam","Guatemala","Guernsey","Guinea","Guinea Bissau","Guyana","Haiti","Honduras","Hong Kong","Hungary","Iceland","India","Indonesia","Iran","Iraq","Ireland","Isle of Man","Israel","Italy","Jamaica","Japan","Jersey","Jordan","Kazakhstan","Kenya","Kuwait","Kyrgyz Republic","Laos","Latvia","Lebanon","Lesotho","Liberia","Libya","Liechtenstein","Lithuania","Luxembourg","Macau","Macedonia","Madagascar","Malawi","Malaysia","Maldives","Mali","Malta","Mauritania","Mauritius","Mexico","Moldova","Monaco","Mongolia","Montenegro","Montserrat","Morocco","Mozambique","Namibia","Nepal","Netherlands","Netherlands Antilles","New Caledonia","New Zealand","Nicaragua","Niger","Nigeria","Norway","Oman","Pakistan","Palestine","Panama","Papua New Guinea","Paraguay","Peru","Philippines","Poland","Portugal","Puerto Rico","Qatar","Reunion","Romania","Russia","Rwanda","Saint Pierre & Miquelon","Samoa","San Marino","Satellite","Saudi Arabia","Senegal","Serbia","Seychelles","Sierra Leone","Singapore","Slovakia","Slovenia","South Africa","South Korea","Spain","Sri Lanka","St Kitts & Nevis","St Lucia","St Vincent","St. Lucia","Sudan","Suriname","Swaziland","Sweden","Switzerland","Syria","Taiwan","Tajikistan","Tanzania","Thailand","Timor L'Este","Togo","Tonga","Trinidad & Tobago","Tunisia","Turkey","Turkmenistan","Turks & Caicos","Uganda","Ukraine","United Arab Emirates","United Kingdom","Uruguay","Uzbekistan","Venezuela","Vietnam","Virgin Islands (US)","Yemen","Zambia","Zimbabwe"])
        relationship_status = random.choice(["Single", "Married", "Situationship", "Crush", "In a relationship", "Love Triangle", "Doesn't like you", "Hates you"])
        first_letter = chr(random.randint(65, 90))
        last_letter = chr(random.randint(65, 90))
        
        bday_day = random.randint(1,31)
        bday_month = random.choice(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])
        bday_year = random.randint(1900, 2027)
        
        separator = (f"{Emojis.SEPERATOR_LINE}\n" * 2)
        
        
        name = random.choice(["hero38036", "anas khan", "bottie bahai", "boris", "osama bin ladne", "jeffery epstein", "Hamster Khan", "ARspider42"])
        name_text = f"{separator}{Emojis.YELLOW_CIRCLE} **Name**: {name}\n" if random.randint(0,100) <= 25 else f"{separator}{Emojis.YELLOW_CIRCLE} **First Letter**: {first_letter}\n"f"{separator}{Emojis.YELLOW_CIRCLE} **Last Letter**: {last_letter}\n"
        
        await inter.response.send_message(
            f"{Emojis.YELLOW_CIRCLE} **Gender**: {gender}\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Birthday**: {bday_day} {bday_month}, {bday_year} ({2026 - bday_year}yo)\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Height**: {height}cm\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Weight**: {weight}kg\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Job**: {job}\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Nationality**: {nationality}\n"
            f"{separator}"
            f"{Emojis.YELLOW_CIRCLE} **Relation Status**: {relationship_status}\n"
            f"{name_text}"
        )
        
    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="dyk",
        description="Send this to them when they don't know. They just don't man."
    )
    async def dyk(self, inter: discord.Interaction):
        embed=discord.Embed(
            title="Did you know that you can mute a channel! CRAZY RIGHT???",
            color=enum.color
        )
        embed.set_image(url="https://i.imgur.com/SOmvEja.png")  
        await inter.response.send_message(embed=embed)
        
    @commands.command(name="dyk")
    async def dykclassic(self, ctx: commands.Context):
        embed=discord.Embed(
            title="Did you know that you can mute a channel! CRAZY RIGHT???",
            color=enum.color
        )
        embed.set_image(url="https://i.imgur.com/SOmvEja.png")  
        await ctx.send(embed=embed)
        
    
async def setup(bot: commands.Bot):
    await bot.add_cog(Misc(bot))