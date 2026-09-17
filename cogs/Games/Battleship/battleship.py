import datetime

import discord

from dataclasses import dataclass, field

from structs.emojis import Emojis

from .enum import ItemEnum
from .enum import SIZE_MAP
from .enum import EMOJI_MAP

from ..typing import Types

@dataclass
class BattleshipPlayer:
    board: list = field(
        default_factory=[[0] * 5 for _ in range(5)]
    )
    buttons: list = field(
        default_factory=[[None] * 5 for _ in range(5)]
    )
    placed_items: dict = field(default_factory=dict)
    next_item_id: int = 1
    view: discord.ui.View | None = None
    controller_view: discord.ui.View | None = None
    board_message: discord.Message | None = None
    controller_message: discord.Message | None = None
    item_select: discord.ui.Select | None = None
    lives: int = 3
    
    items : dict = field(default_factory=lambda: {
        ItemEnum.LONG: 1,
        ItemEnum.MEDIUM: 1,
        ItemEnum.SHORT: 2,
        ItemEnum.BOMB: 3,
    })
    
    vertical: bool = False
    selected: ItemEnum = ItemEnum.MEDIUM
    
class Battleship:
    def __init__(self, player1 : Types.Player, player2 : Types.Player):
        self.players : list[Types.Player] = [player1, player2]
        self.ready_players = set()
        self.turn = 0
        
        self.player_info = {
            player1.id: BattleshipPlayer(),
            player2.id: BattleshipPlayer(),
        }
        
        self.board_message : discord.Message = None
        self.board_inter : discord.Interaction = None
        
    @DeprecationWarning
    @staticmethod
    def make_player_info():
        return {
            "board": [[0] * 5 for _ in range(5)],
            "buttons": [[None] * 5 for _ in range(5)],
            "placed_items": {},
            "next_item_id": 1,
            "view": None,
            "controller_view": None,
            "board_message": None,
            "controller_message": None,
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
    
    def hasUsedAllItems(self, player_id : int):
        return all(
            amount == 0
            for amount in self.player_info[player_id].items.values()
        )
    
    def isReady(self, player_id : int):
        return player_id in self.ready_players
    
    def everyone_ready(self):
        return len(self.ready_players) == 2
        
    def readyUpPlayer(self, player_id : int):
        self.ready_players.add(player_id)
    
    async def start(self, inter: discord.Interaction):
        return
    
    def create_setup_board(self, player_id: int) -> discord.ui.View:
        view = discord.ui.View(timeout=None)

        for row in range(5):
            for col in range(5):
                button = CellButton(self, player_id, row, col)

                self.player_info[player_id].buttons[row][col] = button
                view.add_item(button)

        self.player_info[player_id].view = view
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

        info.item_select = item_select
        info.controller_view = view

        return view
        

    async def on_message_send(self, inter: discord.Interaction, message : discord.Message):
        print(message.id)
        self.board_message = message
        self.board_inter = inter
        
        for player in self.players:
            board_view = self.create_setup_board(player.id)
            controller_view = self.create_controller(player.id)
            
            board_message = await player.send(view=board_view)
            controller_message = await player.send(content="## __Options__",view=controller_view)
            
            player = self.player_info[player.id]
            player.board_message = board_message
            player.controller_message = controller_message
        
        
        
    
class ReadyButton(discord.ui.Button):
    def __init__(self, game : Battleship, player_id : int):
        super().__init__(
            label="Ready!",
            style=discord.ButtonStyle.green
        )
        
        self.game = game
        self.player_id = player_id
        
    def make_embed(self):
        game = self.game
        embed = discord.Embed(
            title=f"{Emojis.LOADING} Waiting for players to setup their board.", 
            description=f"Check your DMs to edit your ship positions!\n{Emojis.TICK} `{len(game.ready_players)}/2` Ready"
        )
        
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)
        
        return embed
        
    async def callback(self, inter : discord.Interaction):
        if not self.game.hasUsedAllItems(self.player_id):
            return await inter.response.send_message("You haven't placed all your items yet!", ephemeral=True)
            
        if self.game.isReady(self.player_id):
            return await inter.response.send_message("You are already ready!", ephemeral=True)

        self.game.readyUpPlayer(self.player_id)
        
        await inter.response.send_message("You're now Ready!", ephemeral=True)
        
        if self.game.everyone_ready():
            return await self.game.start(inter)
        
        """
        embed = self.make_embed()
        try:
            await self.game.board_inter.followup.edit_message(
                content="",
                message_id=self.game.board_message.id,
                embed=embed
            )
        except Exception as e:
            print("[GAMES.BATTLESHIP] An Error occured: ", e)
        """
        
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
        
        info.vertical = not info.vertical
        
        await inter.response.send_message("Rotated the ship!", ephemeral=True)
    
class ItemSelect(discord.ui.Select):
    def __init__(self, game : Battleship, player_id : int):
        super().__init__(
            placeholder="Select a ship or a bomb..",
            options=[
                discord.SelectOption(emoji="🛳️",label=f"Long Ship (x{game.player_info[player_id].items[ItemEnum.LONG]})", value=str(ItemEnum.LONG)),
                discord.SelectOption(emoji="⛴️",label=f"Medium Ship (x{game.player_info[player_id].items[ItemEnum.MEDIUM]})", value=str(ItemEnum.MEDIUM)),
                discord.SelectOption(emoji="🚢",label=f"Short Ship (x{game.player_info[player_id].items[ItemEnum.SHORT]})", value=str(ItemEnum.SHORT)),
                discord.SelectOption(emoji="💣",label=f"Bomb (x{game.player_info[player_id].items[ItemEnum.BOMB]})", value=str(ItemEnum.BOMB))
            ],
        )

        self.game = game
        self.player_id = player_id
        
    def refresh(self):
        items = self.game.player_info[self.player_id].items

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
        self.game.player_info[self.player_id].selected = int(self.values[0])
            
        await inter.response.edit_message(view=self.view)
   
class GuessCellButton(discord.ui.Select):
    def __init__(self, game : Battleship, player_id : int, row : int, col : int):
        super().__init__(
            label="\u200b",
            row=row
        )
        
        self.game = game
        self.player_id = player_id
        
        self.cell_row = row
        self.cell_col = col
    
    async def callback(self, inter : discord.Interaction):
        game = self.game
        
        turn = game.turn
        info_list = list(game.player_info.values())
        
        selected = info_list[turn].board[self.cell_row][self.cell_col]
        
        if selected == 0:
            return inter.response.send_message("")
    
     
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

        board = info.board
        buttons = info.buttons
        placed_items = info.placed_items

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
        selected = info.selected
        isVertical = info.vertical
        
        board = info["board"]
        size = SIZE_MAP[selected]

        if info.items[selected] <= 0:
            await inter.response.send_message(
                "You've already placed all of those.",
                ephemeral=True,
            )
            return
        
        if isVertical:
            cells = [
                (self.cell_row + offset, self.cell_col)
                for offset in range(size)
            ]
        else:
            cells = [
                (self.cell_row, self.cell_col + offset)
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

        item_id = info.next_item_id
        info.next_item_id += 1

        info.placed_items[item_id] = {
            "type": selected,
            "cells": cells.copy(),
        }
        
        for row, col in cells:
            board[row][col] = item_id
        
            
        info.items[selected] -= 1
        info.item_select.refresh()
        
        self.update_view()
        
        await inter.response.edit_message(view=info.view)