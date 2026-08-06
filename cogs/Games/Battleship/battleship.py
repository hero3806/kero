import discord

from .enum import ItemEnum
from .enum import SIZE_MAP
from .enum import EMOJI_MAP

from ..typing import Types

class Battleship:
    def __init__(self, player1 : Types.Player, player2 : Types.Player):
        self.players : list[Types.Player] = [player1, player2]
        self.turn = 1
        
        self.player_info = {
            player1.id: self.make_player_info(),
            player2.id: self.make_player_info(),
        }
        
    @staticmethod
    def make_player_info():
        return {
            "board": [[0] * 5 for _ in range(5)],
            "buttons": [[None] * 5 for _ in range(5)],
            "placed_items": {},
            "next_item_id": 1,
            "view": None,
            "controller_view": None,
            "item_select": None,
            "lives": 3,
            "items": {
                ItemEnum.LONG: 1,
                ItemEnum.MEDIUM: 1,
                ItemEnum.SHORT: 2,
                ItemEnum.BOMB: 3,
            },
            "vertical": False,
            "selected": ItemEnum.MEDIUM,
        }
        
    def populate(self) -> discord.ui.View:
        return None
    
    def create_setup_board(self, player_id: int) -> discord.ui.View:
        view = discord.ui.View(timeout=None)

        for row in range(5):
            for col in range(5):
                button = CellButton(self, player_id, row, col)

                self.player_info[player_id]["buttons"][row][col] = button
                view.add_item(button)

        self.player_info[player_id]["view"] = view
        return view
    
    def create_controller(self, player_id : int):
        view = discord.ui.View(timeout=None)
        
        item_select = ItemSelect(self, player_id)
        ready_button = ReadyButton(self, player_id)
        rotate_button = RotateButton(self, player_id)
        
        view.add_item(ready_button)
        view.add_item(rotate_button)
        view.add_item(item_select)
        
        info = self.player_info[player_id]

        info["item_select"] = item_select
        info["controller_view"] = view

        return view
        

    async def on_message_send(self):
        for player in self.players:
            board_view = self.create_setup_board(player.id)
            controller_view = self.create_controller(player.id)
            
            await player.send(view=board_view)
            await player.send(content="## __Options__",view=controller_view)
        
        
        
    
class ReadyButton(discord.ui.Button):
    def __init__(self, game : Battleship, player_id : int):
        super().__init__(
            label="Ready!",
            style=discord.ButtonStyle.green
        )
        
    
        
class RotateButton(discord.ui.Button):
    def __init__(self, game: Battleship, player_id : int):
        super().__init__(
            label="Rotate 90°",
            style=discord.ButtonStyle.blurple
        )
        
        self.game = game
        self.player_id = player_id
        
    async def callback(self, inter: discord.Interaction):
        info = self.game.player_info[self.player_id]
        
        info["vertical"] = not info["vertical"]
        
        await inter.response.send_message("Rotated the ship!", ephemeral=True)
    
class ItemSelect(discord.ui.Select):
    def __init__(self, game : Battleship, player_id : int):
        super().__init__(
            placeholder="Select a ship or a bomb..",
            options=[
                discord.SelectOption(emoji="🛳️",label=f"Long Ship (x{game.player_info[player_id]["items"][ItemEnum.LONG]})", value=str(ItemEnum.LONG)),
                discord.SelectOption(emoji="⛴️",label=f"Medium Ship (x{game.player_info[player_id]["items"][ItemEnum.MEDIUM]})", value=str(ItemEnum.MEDIUM)),
                discord.SelectOption(emoji="🚢",label=f"Short Ship (x{game.player_info[player_id]["items"][ItemEnum.SHORT]})", value=str(ItemEnum.SHORT)),
                discord.SelectOption(emoji="💣",label=f"Bomb (x{game.player_info[player_id]["items"][ItemEnum.BOMB]})", value=str(ItemEnum.BOMB))
            ],
        )

        self.game = game
        self.player_id = player_id
        
    def refresh(self):
        items = self.game.player_info[self.player_id]["items"]

        self.options = [
            discord.SelectOption(
                emoji="🛳️",
                label=f"Long Ship (x{items[ItemEnum.LONG]})",
                value=str(ItemEnum.LONG),
            ),
            discord.SelectOption(
                emoji="⛴️",
                label=f"Medium Ship (x{items[ItemEnum.MEDIUM]})",
                value=str(ItemEnum.MEDIUM),
            ),
            discord.SelectOption(
                emoji="🚢",
                label=f"Short Ship (x{items[ItemEnum.SHORT]})",
                value=str(ItemEnum.SHORT),
            ),
            discord.SelectOption(
                emoji="💣",
                label=f"Bomb (x{items[ItemEnum.BOMB]})",
                value=str(ItemEnum.BOMB),
            ),
        ]
        
    async def callback(self, inter : discord.Interaction):
        self.game.player_info[self.player_id]["selected"] = int(self.values[0])
            
        await inter.response.edit_message(view=self.view)
        
class CellButton(discord.ui.Button):
    def __init__(self, game : Battleship, player_id : int, row : int, col : int):
        super().__init__(
            label="\u200b",
            row=row
        )
        
        self.game = game
        self.player_id = player_id
        
        self.cell_row = row
        self.cell_col = col

    def update_view(self):
        info = self.game.player_info[self.player_id]

        board = info["board"]
        buttons = info["buttons"]
        placed_items = info["placed_items"]

        for row in range(5):
            for col in range(5):
                item_id = board[row][col]
                button: discord.ui.Button = buttons[row][col]

                if item_id == 0:
                    button.style = discord.ButtonStyle.gray
                    button.emoji = None
                    continue

                item_type = placed_items[item_id]["type"]

                button.style = (
                    discord.ButtonStyle.red
                    if item_type == ItemEnum.BOMB
                    else discord.ButtonStyle.green
                )
                button.emoji = EMOJI_MAP[item_type]
                
        
    async def callback(self, inter: discord.Interaction):
        info = self.game.player_info[self.player_id]
        selected = info["selected"]
        isVertical = info["vertical"]
        
        board = info["board"]
        size = SIZE_MAP[selected]

        if info["items"][selected] <= 0:
            await inter.response.send_message(
                "You've already placed all of those.",
                ephemeral=True,
            )
            return
        
        if not isVertical:
            cells = [
                (self.cell_row, self.cell_col + offset)
                for offset in range(size)
            ]
        else:
            cells = [
                (self.cell_row + offset, self.cell_col)
                for offset in range(size)
            ]

        if any(
            row >= 5 or col >= 5
            for row, col in cells
        ):
            await inter.response.send_message(
                "The ship is too big for this spot!",
                ephemeral=True,
            )
            return

        if any(board[row][col] != 0 for row, col in cells):
            await inter.response.send_message(
                "A ship or bomb is already placed there!",
                ephemeral=True,
            )
            return

        item_id = info["next_item_id"]
        info["next_item_id"] += 1

        info["placed_items"][item_id] = {
            "type": selected,
            "cells": cells.copy(),
        }
        
        for row, col in cells:
            board[row][col] = item_id
        
            
        info["items"][selected] -= 1
        info["item_select"].refresh()
        
        self.update_view()
        
        await inter.response.edit_message(view=info["view"])