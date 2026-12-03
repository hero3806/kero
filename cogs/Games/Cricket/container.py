from __future__ import annotations
import discord

import discord
from discord.utils import MISSING
    
from structs.emojis import Emojis

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .cricket import Cricket

class NameInput(discord.ui.Modal):
    
    name = discord.ui.TextInput(label="Name Input", placeholder="Must be within 3-4 letters!", min_length=3, max_length=4)
    
    def __init__(self, game: Cricket):
        self.game = game
        
        super().__init__(title="Enter your team name!")

    async def on_submit(self, inter: discord.Interaction):
        await self.game.set_name(inter, inter.user.id, self.name.value.upper())
    

class NamePopupButton(discord.ui.Button):
    def __init__(self, game: Cricket):
        self.game = game
        
        super().__init__(
            label="Set your Team Name!"
        )

    async def callback(self, inter: discord.Interaction):
        if inter.user.id not in self.game.player_info:
            return await inter.response.send_message("This is not your game.")
        
        modal = NameInput(self.game)
        
        await inter.response.send_modal(modal)
        
        

class ScoreSelect(discord.ui.Select):
    def __init__(self, game: Cricket):
        self.game = game
        
        super().__init__(
            placeholder="Choose your runs!",
            options=[
                discord.SelectOption(label="1", value="1"),
                discord.SelectOption(label="2", value="2"),
                discord.SelectOption(label="3", value="3"),
                discord.SelectOption(label="4", value="4"),
                discord.SelectOption(label="5", value="5"),
                discord.SelectOption(label="6", value="6"),
                discord.SelectOption(label="10", value="10"),
            ]
        )
        
    async def callback(self, inter: discord.Interaction):
        await self.game.score(inter, inter.user.id, int(self.values[0]))
        

class GameContainer(discord.ui.Container):
    
    announcement_display = discord.ui.TextDisplay("## __Select your runs!__")
    sep1 = discord.ui.Separator()
    
    score_display = discord.ui.TextDisplay("**[HRO] 40    |    50 [BOT]**")
    game_display = discord.ui.TextDisplay("🏏                                                ⚾")
    waiting_display = discord.ui.TextDisplay(f"{Emojis.LOADING} Waiting 0/2")
    
    
    sep2 = discord.ui.Separator()
    
    action_row = discord.ui.ActionRow()
    
    def __init__(self, game: Cricket):
        super().__init__(accent_color=discord.Color.orange())
        
        self.game = game
        self.score_chooser = ScoreSelect(game)
        
        batter_info = game.player_info[game.batter.id]
        baller_info = game.player_info[game.baller.id]
        
        self.score_display.content = f"**[{batter_info.name}] {batter_info.runs}            |            {baller_info.runs} [{baller_info.name}]**"
        
        self.action_row.add_item(self.score_chooser)
        
    def announce(self, text: str):
        self.announcement_display.content = f"## {text}"
    
    def reload_score(self):
        batter_info = self.game.player_info[self.game.batter.id]
        baller_info = self.game.player_info[self.game.baller.id]
        
        self.score_display.content = f"**[{batter_info.name}] {batter_info.runs}            |            {baller_info.runs} [{baller_info.name}]**"
        