from dataclasses import dataclass

import discord

from ..typing import Types
from structs.emojis import Emojis

class TicTacToe:
    def __init__(self, player1: Types.Player, player2: Types.Player):
        self.player1 = player1
        self.player2 = player2
        self.turn = 1
        
        # 0 = empty, 1 = X, 2 = O
        self.board = [[0, 0, 0] for _ in range(3)]
        self.buttons: list[list[CellButton | None]] = [
            [None, None, None] for _ in range(3)
        ]
        
        self.view : discord.ui.View = None
        self.winner : Types.Player = None
        
    
    def populate(self) -> discord.ui.View:
        self.view = discord.ui.View(timeout=None)
        
        for row in range(3):
            for column in range(3):
                button = CellButton(self, row, column)
                self.buttons[row][column] = button
                self.view.add_item(button)
           
        return self.view
    
    def has_won(self, mark: int) -> bool:
        return any(
            all(self.board[row][column] == mark for column in range(3))
            for row in range(3)
        ) or any(
            all(self.board[row][column] == mark for row in range(3))
            for column in range(3)
        ) or all(self.board[i][i] == mark for i in range(3)) or all(
            self.board[i][2 - i] == mark for i in range(3)
        )
        
    async def move(self, inter: discord.Interaction, button: "CellButton"):
        current_player = self.player1 if self.turn == 1 else self.player2
        
        if inter.user.id != current_player.id:
            await inter.response.send_message(
                content="It is not your turn.", ephemeral=True
            )
            return

        if self.board[button.board_row][button.board_col] != 0:
            await inter.response.send_message(
                content="That cell is already taken.", ephemeral=True
            )
            return
        
        self.board[button.board_row][button.board_col] = self.turn
        mark = self.turn
        self.turn = 1 if self.turn == 2 else 2
        next_player = self.player1 if self.turn == 1 else self.player2
        
        label = "❌" if mark == 1 else Emojis.TICTACTOEO
        
        button.emoji = label
        #button.label = label
        button.style = discord.ButtonStyle.red if mark == 1 else discord.ButtonStyle.blurple
        button.disabled = True
        
        if self.has_won(mark):
            self.winner = current_player
            await self.end_game(inter)
            return
        
        # tie
        if all(cell != 0 for row in self.board for cell in row):
            await self.end_game(inter)
            return
        
        message = f"# {"❌"  if self.turn == 1 else Emojis.TICTACTOEO} {next_player.display_name}'s turn!\n`{self.player1.display_name} vs. {self.player2.display_name}`"
        await inter.response.edit_message(content=message, view=self.view)
        
    async def end_game(self, inter: discord.Interaction):
        for row in self.buttons:
            for cell in row:
                if cell is not None:
                    cell.disabled = True
        
        if not self.winner:
            return await inter.response.edit_message(content="## Game has ended!", view=self.view)
                    
        await inter.response.edit_message(content=f"## 🎉 `{self.winner.display_name}` HAS WON THE GAME!\n congrats lowk thats impressiev", view=self.view)
        
class CellButton(discord.ui.Button):
    def __init__(self, GameObject: TicTacToe, row, column):
        super().__init__(
            label="\u200b",
            style=discord.ButtonStyle.gray,
            row=row
        )
        
        self.game = GameObject
        self.board_row = row
        self.board_col = column
        
    async def callback(self, inter):
        await self.game.move(inter, self)