from dataclasses import dataclass

import discord

from structs.emojis import Emojis

from ..typing import Types

from .container import GameContainer
from .container import NamePopupButton


@dataclass
class CricketPlayer:
    name: str | None = None
    runs: int = 0
    scoring: int = 0

class Cricket:
    
    def __init__(self, batter: Types.Player, baller: Types.Player):
        self.batter = batter
        self.baller = baller
        
        self.player_info = {
            self.batter.id: CricketPlayer(),
            self.baller.id: CricketPlayer()
        }
        
        self.changed = False
        self.container: GameContainer | None = None
    
    def get_name(self, user_id: int):
        return self.player_info[user_id].name
    
    async def set_name(self, inter: discord.Interaction, user_id: int, name: str):
        try:
            self.player_info[user_id].name = name
            
            if all(player.name is not None for player in self.player_info.values()):
                self.container = GameContainer(self)
                
                view = discord.ui.LayoutView(timeout=None)
                view.add_item(self.container)
                                
                await inter.response.edit_message(
                    content=None,
                    embeds=[],
                    view=view
                )
                
            else:
                await inter.response.send_message("Successfully set name!", ephemeral=True)
        except Exception as e:
            print(e)
            
    async def score(self, inter: discord.Interaction, user_id: int, score: int):
        try:
            await inter.response.defer()
            
            if self.player_info[user_id].scoring != 0:
                await inter.response.send_message(
                    "You've already selected your runs!",
                    ephemeral=True
                )
                return

            self.player_info[user_id].scoring = score
            
            if all(player.scoring != 0 for player in self.player_info.values()):
                scores = [player.scoring for player in self.player_info.values()]
                
                if scores[0] == scores[1]:
                    self.player_info[self.batter.id].scoring = 0
                    self.player_info[self.baller.id].scoring = 0
                    
                    if not self.changed:
                        await self.change_turn(inter)
                    else:
                        await self.end_game(inter)
                        
                    return
                
                self.player_info[self.batter.id].runs += self.player_info[self.batter.id].scoring
                if self.changed and self.player_info[self.batter.id].runs > self.player_info[self.baller.id].runs:
                    return await self.end_game()
                
                self.container.announce(f":baseball: {self.get_name(self.batter.id)} makes {self.player_info[self.batter.id].scoring} runs!")
                self.container.reload_score()
                
                self.player_info[self.batter.id].scoring = 0
                self.player_info[self.baller.id].scoring = 0
                
                self.container.waiting_display.content = f"{Emojis.LOADING} Waiting 0/2"
                
                await inter.edit_original_response(view=self.container.view)
            else:
                self.container.announce("__Select your runs!__")
                self.container.waiting_display.content = f"{Emojis.LOADING} Waiting 1/2"
                
                await inter.edit_original_response(view=self.container.view)
                
        except Exception as e:
            print(e)
            
            
    async def change_turn(self, inter: discord.Interaction):        
        self.container.announce(f":boom: {self.get_name(self.batter.id)} is out!")
        
        old_batter = self.batter
        
        self.batter = self.baller
        self.baller = old_batter
        
        self.changed = True
        
        self.container.reload_score()
        self.container.waiting_display.content = f"{Emojis.LOADING} Waiting 0/2"
        
        await inter.edit_original_response(view=self.container.view)
        
        
    
    async def end_game(self, inter: discord.Interaction):
        batter = self.player_info[self.batter.id]
        baller = self.player_info[self.baller.id]

        self.container.action_row.children[0].disabled = True

        if batter.runs > baller.runs:
            winner = self.batter
        elif baller.runs > batter.runs:
            winner = self.baller
        else:
            winner = None

        if winner is None:
            self.container.announce(
                "🏏 **It's a tie!**\n"
                f"Final Score: {batter.runs} - {baller.runs}"
            )
        else:
            self.container.announce(
                f"🏆 **{self.get_name(winner.id)} wins!**\n"
                f"Final Score: {batter.runs} - {baller.runs}"
            )

        await inter.edit_original_response(view=self.container.view)
        
        
    def populate(self):
        view = discord.ui.View()
        view.add_item(NamePopupButton(self))
        
        return view
        