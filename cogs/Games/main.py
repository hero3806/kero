import discord
from discord import ButtonStyle, app_commands
from discord.ext import commands

from .tictactoe import TicTacToe
from structs.messages import Messages

class PlayButton(discord.ui.Button):
    def __init__(self, host: discord.Member | discord.User):
        super().__init__(style = ButtonStyle.blurple, label="Join!")
        self.host = host
        
    async def callback(self, inter: discord.Interaction):
        if inter.user.id == self.host.id:
            await inter.response.send_message(
                embed=Messages.error("You cannot play with yourself, isn't that obvious?"),
                ephemeral=True,
            )
            return
        
        game = TicTacToe(self.host, inter.user)
        await inter.response.edit_message(content=f"# ❌ {self.host.display_name}'s turn!", view=game.populate())

class Games(commands.Cog):
    def __init__(self, client: commands.Bot):
        self.client = client

    @app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
    @app_commands.user_install()
    @app_commands.command(
        name="tictactoe",
        description="Play TicTacToe with your friends!"
    )
    async def tictactoe(self, inter: discord.Interaction):
        view = discord.ui.View()
        view.add_item(PlayButton(inter.user))
        
        await inter.response.send_message("## Play TicTacToe with me!\nClick the `Join!` below!", view=view)

async def setup(bot: commands.Bot):
    await bot.add_cog(Games(bot))