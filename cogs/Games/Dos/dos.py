from dataclasses import dataclass
import random
import traceback

import discord

from ..typing import Types

from .enum import Card, CardColor, CardType

from .container import DeckView, GameView
    

@dataclass
class DosPlayer:
    deck: list[Card]
    drawn: bool = False
    hand_message: discord.WebhookMessage | None = None
    hand_view: DeckView | None = None

class Dos:
    def __init__(self, player1: Types.Player, player2: Types.Player):
        self.players = (player1, player2)
        self.turn : Types.Player = random.choice(self.players)
        
        self.players_info = {
            player: DosPlayer(deck=[])
            for player in self.players
        }
        
        self.finished = False
        self.winner: Types.Player | None = None

        self.draw_pile = self.generate_deck()
        self.discard_pile: list[Card] = []

        self.container : GameView | None = None
        self.message : discord.Message | None = None
        
        self.deal_cards()
        self.start_game()
        
    def generate_deck(self) -> list[Card]:
        deck = []

        colors = [
            CardColor.RED,
            CardColor.BLUE,
            CardColor.GREEN,
            CardColor.YELLOW
        ]

        for color in colors:
            deck.append(Card(color, CardType.NUMBER, 0))

            for number in range(1, 10):
                for _ in range(2):
                    deck.append(Card(color, CardType.NUMBER, number))

            for card_type in (
                CardType.SKIP,
                CardType.REVERSE,
                CardType.DRAW_TWO
            ):
                for _ in range(2):
                    deck.append(Card(color, card_type))

        for _ in range(4):
            deck.append(Card(CardColor.WILD, CardType.WILD))
            deck.append(Card(CardColor.WILD, CardType.DRAW_FOUR))

        random.shuffle(deck)

        return deck
    
    def deal_cards(self):
        for player in self.players:
            self.players_info[player].deck = [
                self.draw_pile.pop()
                for _ in range(7)
            ]
            
    def start_game(self):
        while True:
            card = self.draw_pile.pop()

            if card.type == CardType.NUMBER:
                self.discard_pile.append(card)
                break

            self.draw_pile.insert(0, card)
            
    def next_turn(self):
        first, second = self.players
        if self.turn == first:
            self.turn = second
        else:
            self.turn = first
        
            
    def get_deck(self, player: Types.Player) -> list[Card] | None:
        player_info = self.players_info.get(player)
        return player_info.deck if player_info else None
            
    def populate(self) -> discord.ui.LayoutView:
        view = discord.ui.LayoutView(timeout=None)

        container = GameView(self)
        view.add_item(container)

        self.container = container

        return view
    
    def is_valid(self, card: Card) -> bool:
        top = self.discard_pile[-1]

        if card.color == CardColor.WILD:
            return True

        if card.color == top.color:
            return True

        if (
            card.type == CardType.NUMBER
            and top.type == CardType.NUMBER
            and card.value == top.value
        ):
            return True

        if card.type == top.type:
            return True

        return False
        
    async def play_card(self, player: Types.Player, card: Card) -> bool:
        if self.finished:
            return False

        player_info = self.players_info[player]

        if card not in player_info.deck:
            return False

        if not self.is_valid(card):
            return False

        player_info.deck.remove(card)
        self.discard_pile.append(card)

        if not player_info.deck:
            await self.end_game(player)
            return True

        self.next_turn()

        self.container.refresh()

        if self.message:
            await self.message.edit(
                view=self.container.view
            )

        return True
        
    async def end_game(self, winner: Types.Player):
        self.finished = True
        self.winner = winner

        self.container.refresh()

        if self.message:
            await self.message.edit(
                view=self.container.view
            )
        
    
    def can_draw(self, player: Types.Player) -> bool:
        return not self.players_info[player].drawn
    
    def draw_card(self, player: Types.Player) -> Card:
        player_info = self.players_info[player]
        card = self.draw_pile.pop()
        
        player_info.deck.append(card)
        
        return card
    
    async def on_message_send(self, _, message: discord.Message):
        self.message = message