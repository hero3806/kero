import discord
from discord.ext import commands
from discord.ui import Button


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
            
class TicTacToeView(discord.ui.View):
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
            
        
    


# MAIN CLASS OK YOU STUPID DUMBASS

class Games(commands.Cog):
    def __init__(self,client:commands.Bot):
        self.client = client
        
    def get_image(self,IMG:str):
        return f"images/{IMG}"
        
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
            
    
            
            
        
        
    
async def setup(bot):
    await bot.add_cog(Games(bot))