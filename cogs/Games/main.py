import datetime
import random
from typing import Callable

import discord
from discord import ButtonStyle, app_commands
from discord.ext import commands

from structs.emojis import Emojis

from .Battleship.battleship import Battleship
from .TicTacToe.tictactoe import TicTacToe
from .Chess.chess import Chess
from .Cricket.cricket import Cricket
from .Dos.dos import Dos

from .typing import Types
from structs.messages import Messages

class GameJoinButton(discord.ui.Button):
    def __init__(self, host: Types.Player, game: Callable[[Types.Player, Types.Player], object], opening_message: Callable[[object], str | discord.Embed]):
        super().__init__(style = ButtonStyle.blurple, label="Join!")
        self.host = host
        
        self.factory = game
        self.opening_message = opening_message
        
        
    async def callback(self, inter: discord.Interaction):
        if inter.user.id == self.host.id:
            await inter.response.send_message(
                embed=Messages.error("You cannot play with yourself, isn't that obvious?"),
                ephemeral=True,
            )
            return
        
        first, second = (
            (self.host, inter.user)
            if random.randint(0, 1) == 0
            else (inter.user, self.host)
        )
        
        game = self.factory(first, second)
        
        message = self.opening_message(game)
        sent_message : discord.Message = inter.message
        if isinstance(message, str):
            await inter.response.edit_message(
                content=message,
                view=game.populate()
            )
        else:
            message.timestamp = datetime.datetime.now(datetime.timezone.utc)
            await inter.response.edit_message(
                content="",
                embed=message,
                view=game.populate()
            )
        
        setup_callback = getattr(game, "on_message_send", None)

        if setup_callback is not None:
            await setup_callback(inter, sent_message)
        

class Games(commands.Cog):
    
    def __init__(self, client: commands.Bot):
        self.client = client

    games_appcommand = app_commands.Group(
        name="game",
        description="Play a wide variety of games provided by Kero!",
        allowed_contexts=app_commands.AppCommandContext(guild=True, dm_channel=True, private_channel=True),
        allowed_installs=app_commands.AppInstallationType(user=True)
    )
    
    @games_appcommand.command(
        name="tictactoe",
        description="Play TicTacToe with your friends!"
    )
    async def tictactoe(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(GameJoinButton(
            host=inter.user,
            game=TicTacToe,
            opening_message=lambda game:
                f"# ❌ {game.player1.display_name}'s turn!\n`{game.player1.display_name} [X] vs. {game.player2.display_name} [O]`"
        ))
        
        await inter.response.send_message("## Play TicTacToe with me!\nClick the `Join!` below!", view=view)
        
    @games_appcommand.command(
        name="chess",
        description="Challenge your friends in a chess match!"
    )
    async def chess(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(GameJoinButton(
            host=inter.user,
            game=Chess,
            opening_message= lambda game:
                f"`{game.white_player} [W] vs. {game.black_player} [B]`"
        ))
        
        
        await inter.response.send_message("## Play Chess with me!\nClick the `Join!` below!", view=view)
        
    @games_appcommand.command(
        name="battleship",
        description="Be the captain and defeat your opponent!"
    )
    async def battleship(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(GameJoinButton(
            host=inter.user,
            game=Battleship,
            opening_message= lambda game:
                discord.Embed(
                    title=f"{Emojis.LOADING} Waiting for players to setup their board.", 
                    description=f"Check your DMs to edit your ship positions!\n{Emojis.TICK} `0/2` Ready"
                )
        ))
        
        await inter.response.send_message("## Play Battleship with me!\nClick the `Join!` below!", view=view)
        
    @games_appcommand.command(
        name="cricket",
        description="Play hand-cricket right on Discord!"
    )
    async def cricket(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(GameJoinButton(
            host=inter.user,
            game=Cricket,
            opening_message= lambda game:
                discord.Embed(
                    description=f"{Emojis.LOADING} Waiting for players to set their name..."
                )
        ))
        
        await inter.response.send_message("## Play Cricket with me!\nClick the `Join!` button below!", view=view)
        
    @games_appcommand.command(
        name="dos",
        description="Play DOS! Definitely not related to another spanish number.."
    )
    async def cricket(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(GameJoinButton(
            host=inter.user,
            game=Dos,
            opening_message= lambda game: ""
        ))
        
        await inter.response.send_message("## Play DOS with me!\nClick the `Join!` button below!", view=view)

async def setup(bot: commands.Bot):
    await bot.add_cog(Games(bot))