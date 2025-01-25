from io import BytesIO
import json
import os
import aiohttp
import discord
from discord.ext import commands
from discord.ui import Button, View
from PIL import Image, ImageDraw, ImageFont


class TicTacToeBTTNS(Button):
    def __init__(self, label:str, row:int, col:int, game_view: discord.ui.View, user: discord.User):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, row=row)
        self.row = row
        self.col = col
        self.game_view = game_view
        self.User = user
        
    async def callback(self, interaction:discord.Interaction):
        try:
            if self.label == "\u200b" and interaction.user.id == self.User.id:
                symbol = "❎" if self.game_view.turn else "⭕"
                self.label = symbol
                self.style = discord.ButtonStyle.danger if symbol == "❎" else discord.ButtonStyle.primary
                self.disabled = True
                
                self.game_view.board[self.row][self.col] = symbol  
                
                if self.check_win(symbol):
                    await interaction.response.edit_message(content=f"# Welcome to Tic Tac Toe! \n ## - How to play? \n This game is played with 2 players, you and the opponent. You pick your symbol (\"X\" or \"O\") and try to get 3-across. \n\n **Current Turn: {"⭕" if not self.game_view.turn else "❎"}** \n # {symbol} WINS!", view=self.game_view)
                    self.game_view.disable_all_buttons()
                    return
                self.game_view.turn = not self.game_view.turn
                await interaction.response.edit_message(content=f"# Welcome to Tic Tac Toe! \n ## - How to play? \n This game is played with 2 players, you and the opponent. You pick your symbol (\"X\" or \"O\") and try to get 3-across. \n\n **Current Turn: {"⭕" if not self.game_view.turn else "❎"}**",view=self.game_view)
            else:
                await interaction.response.send_message(f"no ur not hacking lmfao", ephemeral=True)
                
            print(f"Pressed the button at row {self.row+1}, Column {self.col+1}")
        except Exception as e:
            print(e)
    
    def check_win(self, symbol: str):
        board = self.game_view.board
        
        for i in range(3):
            if all(board[i][j] == symbol for j in range(3)):
                return True
            if all(board[j][i] == symbol for j in range(3)):
                return True
            
            if all(board[i][i] == symbol for i in range(3)):
                return True
            if all(board[i][2-i] == symbol for i in range(3)):
                return True
        
        return False

class TicTacToeMatchUp(Button):
    def __init__(self, game_view: discord.ui.View, author_id: int):
        super().__init__(label="Join!", style=discord.ButtonStyle.primary)
        self.opp = None
        self.game_view = game_view
        self.author_id = author_id
        
    async def callback(self, interaction:discord.Interaction):
        try:
            if interaction.user.id == self.author_id:
                await interaction.response.send_message("You cannot join the game you created!", ephemeral=True)
            elif self.opp is not None:
                await interaction.response.send_message("Someone has already joined this game!", ephemeral=True)
            else:
                self.opp = interaction.user
                await interaction.message.edit(content=f"{interaction.user.mention} has joined the game. Starting the game...")
                await self.game_view.game_start(interaction,self.opp)
        except Exception as e:
            print(e)
            
class TicTacToeView(View):
    def __init__(self,author_id: int, timeout: float = None):
        super().__init__(timeout=timeout)
        self.add_item(TicTacToeMatchUp(self, author_id))
        self.board = [["\u200b" for _ in range(3)] for _ in range(3)]
                
    async def game_start(self, interaction:discord.Interaction, user: discord.User):
        self.user = user
        
        self.clear_items()
        for row in range(3):
            for col in range(3):
                button = TicTacToeBTTNS(label="\u200b", row=row, col=col, game_view=self, user=self.user)
                self.add_item(button)
                
            await interaction.message.edit(
            content="# Welcome to Tic Tac Toe! \n"
                    "## - How to play? \n"
                    "This game is played with 2 players, you and the opponent. "
                    "You pick your symbol (\"X\" or \"O\") and try to get 3-across. \n\n"
                    "**Current Turn: ❎**",
            view=self
        )
                
    def disable_all_buttons(self):
        for item in self.children:
            item.disabled = True
            

class Select(discord.ui.Select):
    def __init__(self):
        options=[
            discord.SelectOption(label="x2 Clicks!", emoji="<:cursorx2:1329368974093189213>",description="Doubles your clicks per click."),
            discord.SelectOption(label="Grimace Shake!", emoji="<:GRIMACE:1329367037381836880>",description="Gives you 1 click every hour.")
        ]
        super().__init__(placeholder="Select an Item", max_values=1,min_values=1,options=options)
        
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
            
    async def callback(self, inter:discord.Interaction):
        file="serverSetting/Users/clicks.json"
        clicks = self.load_json(file)
        user_id = str(inter.user.id)
        if not clicks[user_id]:
            await inter.response.send_message("You have not clicked yet! Do \"$skibidiclicker\" to get started!")
            return
        
        if "x2clicks" not in clicks[user_id]:
            clicks[user_id]["x2clicks"] = False
        if "grimaceshake" not in clicks[user_id]:
            clicks[user_id]["grimaceshake"] = False
        
        if self.values[0] == "x2 Clicks!":
            if clicks[user_id]["clicks"] >= 50:
                if clicks[user_id]["x2clicks"] == True:
                    await inter.response.send_message("You have already bought this item!", ephemeral=True)
                    return
                
                clicks[user_id]["clicks"]-=50
                clicks[user_id]["x2clicks"] = True
                self.dump_json(file,clicks)
                await inter.response.send_message("Succesfully purchased [<:cursorx2:1329368974093189213> x2 Clicks]! :white_check_mark:")
            else:
                await inter.response.send_message("Not enough clicks to purchase this item!", ephemeral=True)
                    
            if self.values[0] == "Grimace Shake!":
                if clicks[user_id]["clicks"] >= 100:
                    if clicks[user_id]["grimaceshake"] == True:
                        await inter.response.send_message("You have already bought this item!", ephemeral=True)
                        return
                    
                    clicks[user_id]["clicks"]-=100
                    clicks[user_id]["grimaceshake"] = True
                    self.dump_json(file,clicks)
                    await inter.response.send_message("Succesfully purchased [<:cursorx2:1329368974093189213> x2 Clicks]! :white_check_mark: (this doesnt work yet lmfao)")
                else:
                    await inter.response.send_message("Not enough clicks to purchase this item!", ephemeral=True)
                    
class SelectView(discord.ui.View):
    def __init__(self, *, timeout = 180):
        super().__init__(timeout=timeout)
        self.add_item(Select())
            
        
    


# MAIN CLASS OK YOU STUPID DUMBASS

class Games(commands.Cog):
    def __init__(self,client:commands.Bot):
        self.client = client
        self.font_large = ImageFont.truetype(self.get_font("ARIAL"),size=80)
        self.font_small = ImageFont.truetype(self.get_font("ARIAL"),size=40)
        self.clicks_cache = self.load_json("serverSetting/Users/clicks.json")
        self.session = aiohttp.ClientSession()
        self.image_cache = {
            "skibidiclicker": Image.open(self.get_image("skibidiclicker"))
        }
        self.avatar_cache = {}
        
    
        
    def get_image(self,IMG:str):
        return f"resources/images/{IMG}.png"
    
    def get_font(self,FONT:str):
        return f"resources/fonts/{FONT}.TTF"
    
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
            
    def shopembed(self):
        embed=discord.Embed(
            title="Skibidi Clicker Shop",
            description="Buy some very skibidi and demure upgrades and items for your clicking journey! Keep being a sigma"
        ).add_field(name="Items: ", value="", inline=False)
        
        embed.add_field(name="<:cursor:1329367545462915075> 50 Clicks", value="<:cursorx2:1329368974093189213> x2 Clicks (Permanent) \n\n **Description:** \n Doubles your clicks per click.", inline=True)
        embed.add_field(name="<:cursor:1329367545462915075> 100 Clicks", value="<:GRIMACE:1329367037381836880> +1 Clicks/hr (Permanent) \n\n **Description:** \n Gives you 1 click every hour.", inline=True)
        
        return embed
            
            
    async def create_image(self, image, clicks, user:discord.User):
        with self.image_cache["skibidiclicker"].copy() as img:
            draw = ImageDraw.Draw(img)
            
            # Common Colour
            color=(0,0,0)
            
            # Clicks Label
            clicksTXT=f"Clicks:{clicks}"
            positionCLICKS= (0,250)
            
            draw.text(positionCLICKS, clicksTXT, fill=color, font=self.font_large)
            
            # User Avatar
            avatar_url = user.avatar.url
            avatar_bytes = self.avatar_cache.get(avatar_url)
            if not avatar_bytes:
                avatar_bytes = await self.get_avatar_bytes(avatar_url)
            
            overlay_image = Image.open(BytesIO(avatar_bytes))
            overlay_image = overlay_image.resize((100,100))
            overlay_position = (img.width - overlay_image.width - 20, img.height - overlay_image.height - 20)
            
            img.paste(overlay_image, overlay_position, overlay_image if overlay_image.mode == 'RGBA' else None) 
            
            # User Name
            name=user.name
            name_bbox = self.font_small.getbbox(name)
            name_width=name_bbox[2] - name_bbox[0]
            name_position = (overlay_position[0] - name_width - 10, overlay_position[1] + (overlay_image.height - name_bbox[3]) // 2)
            
            draw.text(name_position, name, fill=color, font=self.font_small)
            
            
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)
            
            return buffer
        
    async def get_avatar_bytes(self, avatar_url: str) -> bytes:
        """Helper function to fetch the avatar as bytes."""
        if avatar_url in self.avatar_cache:
            return self.avatar_cache[avatar_url]
        async with self.session.get(avatar_url) as response:
            if response.status == 200:
                avatar_bytes = await response.read()
                self.avatar_cache[avatar_url] = avatar_bytes
                return avatar_bytes
            else:
                raise Exception(f"Failed to fetch avatar, status code: {response.status}")
        return self.avatar_cache[avatar_url]
    
    @commands.Cog.listener()
    async def on_close(self):
        await self.session.close()

    
    @commands.command()
    async def tictactoe(self,ctx:commands.Context):
        try:
            author_id = ctx.author.id
            game_view = TicTacToeView(author_id=author_id, timeout=None)
            
            await ctx.send(
                "# Welcome to Tic Tac Toe! \n"
                "## - How to play? \n"
                "This game is played with 2 players, you and the opponent. "
                "You pick your symbol (\"X\" or \"O\") and try to get 3-across.",
                view=game_view
            )
        except Exception as e:
            print(e)
            
            
    @commands.command()
    async def skibidiclicker(self,ctx:commands.Context):
        try:
            image = self.get_image("skibidiclicker")
            view = discord.ui.View(timeout=None)
            file = "serverSetting/Users/clicks.json"
            
            user_id = str(ctx.author.id)
            
            if user_id not in self.clicks_cache:
                self.clicks_cache[user_id]={"clicks": 0, "x2clicks": False, "grimaceshake": False}
            
            author_id = ctx.author.id
            
            img = await self.create_image(image, clicks=self.clicks_cache[user_id]["clicks"], user=ctx.author)
            
            
            shop=Button(label="Shop", style=discord.ButtonStyle.green)
            clicker=Button(label="Click Toilet")
            
            # Clicker Button Callback
            async def clickcallback(inter:discord.Interaction):
                try:
                    clicker.disabled = True
                    if inter.user.id != author_id:
                        await inter.response.send_message("This is not your clicker, Do \"$skibidiclicker\" to get started!", ephemeral=True)
                        return
                    if not inter.response.is_done():
                        await inter.response.defer()
                    if self.clicks_cache[user_id]["x2clicks"]:
                        self.clicks_cache[user_id]["clicks"] += 2
                    else:
                        self.clicks_cache[user_id]["clicks"] += 1
                    self.dump_json(file,self.clicks_cache)
                    img = await self.create_image(image, clicks=self.clicks_cache[user_id]["clicks"], user=ctx.author)
                    
                    img_file=discord.File(fp=img, filename="skibidiclicker.png")
                    await inter.message.edit(attachments=[img_file])
                    
                except Exception as e:
                    print(f"ERROR FOUND ON BUTTON CALLBACK: {e}")
                finally:
                    clicker.disabled = False
                    
                    
            # Shop Button Callback
            async def shopcallback(inter:discord.Interaction):
                if inter.user.id != author_id:
                    await inter.response.send_message("This is not your clicker, Do \"$skibidiclicker\" to get started!", ephemeral=True)
                    return
                embed = self.shopembed()
                
                await inter.response.send_message(embed=embed,ephemeral=True,view=SelectView())
                
            clicker.callback = clickcallback
            shop.callback = shopcallback
                
            view.add_item(clicker)
            view.add_item(shop)
            
            await ctx.send(file=discord.File(fp=img, filename="skibidiclicker.png"), view=view)
        except Exception as e:
            print(f"ERROR FOUND!: {e}")
            
    @commands.command()
    async def skibidileaderboard(self, ctx:commands.Context):
        file = f"serverSetting/Users/clicks.json"
        user_id = str(ctx.author.id)
        embed = discord.Embed(
            title="Server Clicks Leaderboard",
            color=discord.Color.from_rgb(38, 40, 43)
        )
        embed.set_thumbnail(url=ctx.guild.icon)
        
        counts = self.load_json(file)
        
        print(f"Loaded counts: {counts}")
        
        if not counts:
            embed.description = "No one has used skibidi clicker in this server."
            await ctx.send(embed=embed)
            return
        
        try:
            sorted_counts = sorted(counts.items(), key=lambda x: x[1]["clicks"], reverse=True)
        except Exception as e:
            print(f"ERROR FOUND IN LOADING KEY!: {e}")
            
        top_10 = sorted_counts[:10]
        
        description = ""
        for index, (user_id, data) in enumerate(top_10, start=1):
            user = ctx.guild.get_member(int(user_id))
            user_display = user.mention if user else f"User {user_id}"
            
            countsDATA = data["clicks"]
            
            description += f"**{index}. {user_display}** > {countsDATA} Clicks\n"
            
        embed.description = description
        await ctx.send(embed=embed)
        
        
    
async def setup(bot):
    await bot.add_cog(Games(bot))