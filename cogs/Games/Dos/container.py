from __future__ import annotations

import discord

from structs import enum
from .enum import Card, get_card_emoji

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .dos import Dos

class GameView(discord.ui.Container):
    def __init__(self, game: Dos):
        super().__init__(
            accent_color=enum.uno_red
        )

        self.game = game
        self.refresh()
        
    def refresh(self):
        self.clear_items()

        if self.game.finished:
            self.add_item(
                discord.ui.TextDisplay(
                    f"# 🏆 Game Over!\n"
                    f"**{self.game.winner.mention}** won DOS!"
                )
            )

            self.add_item(discord.ui.Separator())

            self.add_item(
                discord.ui.TextDisplay(
                    "Thanks for playing!"
                )
            )
            return

        self.add_item(
            discord.ui.TextDisplay(
                "# DOS!\n"
                f"It's {self.game.turn.mention}'s turn!"
            )
        )

        self.add_item(discord.ui.Separator())

        top_card = self.game.discard_pile[-1]

        self.add_item(
            discord.ui.TextDisplay(
                f"### Pile\n{get_card_emoji(top_card)}"
            )
        )

        self.add_item(discord.ui.Separator())

        action_row = discord.ui.ActionRow()
        action_row.add_item(DeckViewButton(self.game))

        self.add_item(action_row)


class DeckViewButton(discord.ui.Button):
    def __init__(self, game: Dos):
        super().__init__(
            style=discord.ButtonStyle.green,
            label="View your Deck"
        )
        
        self.game = game
        
    async def callback(self, inter: discord.Interaction):
        deck = self.game.get_deck(inter.user)

        if deck is None:
            return await inter.response.send_message(
                "You aren't participating in this game!",
                ephemeral=True
            )

        view = discord.ui.LayoutView()
        deck_container = DeckView(self.game, deck, inter.user.id)
        view.add_item(deck_container)

        await inter.response.send_message(
            view=view,
            ephemeral=True
        )

        player_info = self.game.players_info[inter.user]
        player_info.hand_message = await inter.original_response()
        player_info.hand_view = deck_container
    
class DrawCardButton(discord.ui.Button):
    def __init__(self, game: Dos, deck_view: "DeckView"):
        super().__init__(
            style=discord.ButtonStyle.red,
            label="Draw a Card"
        )
        
        self.game = game
        self.deck_view = deck_view
        
    async def callback(self, inter: discord.Interaction):
        if self.game.turn != inter.user:
            return await inter.response.send_message(
                "This is not your turn!",
                ephemeral=True
            )
            
        if not self.game.can_draw(inter.user):
            return await inter.response.send_message(
                "You can only draw once & you cannot draw while it's not your turn!",
                ephemeral=True
            )
        
        self.game.draw_card(player=inter.user)
        
        self.deck_view.refresh()
        
        await inter.response.edit_message(view=self.view)

class CardButton(discord.ui.Button):
    def __init__(
        self,
        deck: list[Card],
        deck_view: "DeckView",
        card: Card,
        card_index: int,
        game: Dos
    ):
        super().__init__(
            style=discord.ButtonStyle.secondary,
            emoji=get_card_emoji(card),
            custom_id=f"uno:card:{card_index}"
        )

        self.game = game
        self.deck_view = deck_view
        self.card = card
        self.deck = deck

    async def callback(self, inter: discord.Interaction):
        if self.game.finished:
            return await inter.response.send_message(
                "The game has ended!",
                ephemeral=True
            )

        if self.game.turn.id != inter.user.id:
            return await inter.response.send_message(
                "It's not your turn!",
                ephemeral=True
            )

        if self.card not in self.deck:
            return await inter.response.send_message(
                "This card is no longer in your hand!",
                ephemeral=True
            )

        await inter.response.defer()

        success = await self.game.play_card(inter.user, self.card)

        if success:
            player_info = self.game.players_info[inter.user]

            if player_info.hand_view and player_info.hand_message:
                player_info.hand_view.refresh()

                await player_info.hand_message.edit(
                    view=player_info.hand_view.view
                )
        
        


class DeckView(discord.ui.Container):

    def __init__(
        self,
        game: Dos,
        deck: list[Card],
        owner_id: int | None = None,
    ):
        super().__init__(
            accent_color=enum.uno_red,
            id=1
        )

        self.deck = deck
        self.owner_id = owner_id
        self.game = game

        self.refresh()

    def refresh(self):
        self.clear_items()
        
        self.add_item(
            discord.ui.TextDisplay(
                f"# Your Hand\n"
                f"Choose a card to play. **{len(self.deck)} cards remaining.**"
            )
        )

        self.add_item(discord.ui.Separator())
        
        # Five buttons per row
        if not len(self.deck) == 0:
            for start in range(0, len(self.deck), 4):
                row = discord.ui.ActionRow()

                for index in range(start, min(start + 4, len(self.deck))):
                    card = self.deck[index]

                    button = CardButton(
                        deck=self.deck,
                        deck_view=self,
                        card=card,
                        card_index=index,
                        game=self.game
                    )
                    
                    row.add_item(button)

                self.add_item(row)

            self.add_item(discord.ui.Separator())
        else:
            self.add_item(
                discord.ui.TextDisplay(
                    "# Your hand is empty!"
                )
            )
            
        controller_row = discord.ui.ActionRow()
        controller_row.add_item(DrawCardButton(game=self.game, deck_view=self))
        
        self.add_item(discord.ui.Separator())
        self.add_item(controller_row)
        self.add_item(
            discord.ui.TextDisplay(
                "-# DOS • Select a card to play"
            )
        )