from dataclasses import dataclass
from enum import Enum, auto

from structs.emojis import Emojis


class CardColor(Enum):
    RED = auto()
    BLUE = auto()
    GREEN = auto()
    YELLOW = auto()
    WILD = auto()


class CardType(Enum):
    NUMBER = auto()
    SKIP = auto()
    REVERSE = auto()
    DRAW_TWO = auto()
    WILD = auto()
    DRAW_FOUR = auto()


@dataclass(frozen=True)
class Card:
    color: CardColor
    type: CardType
    value: int | None = None
    
CARD_EMOJIS = {
    CardColor.RED: {
        0: Emojis.RED_0,
        1: Emojis.RED_1,
        2: Emojis.RED_2,
        3: Emojis.RED_3,
        4: Emojis.RED_4,
        5: Emojis.RED_5,
        6: Emojis.RED_6,
        7: Emojis.RED_7,
        8: Emojis.RED_8,
        9: Emojis.RED_9,
        CardType.DRAW_TWO: Emojis.RED_DRAW_2,
        CardType.REVERSE: Emojis.RED_REVERSE,
        CardType.SKIP: Emojis.RED_SKIP,
    },
    CardColor.BLUE: {
        0: Emojis.BLUE_0,
        1: Emojis.BLUE_1,
        2: Emojis.BLUE_2,
        3: Emojis.BLUE_3,
        4: Emojis.BLUE_4,
        5: Emojis.BLUE_5,
        6: Emojis.BLUE_6,
        7: Emojis.BLUE_7,
        8: Emojis.BLUE_8,
        9: Emojis.BLUE_9,
        CardType.DRAW_TWO: Emojis.BLUE_DRAW_2,
        CardType.REVERSE: Emojis.BLUE_REVERSE,
        CardType.SKIP: Emojis.BLUE_SKIP,
    },
    CardColor.GREEN: {
        0: Emojis.GREEN_0,
        1: Emojis.GREEN_1,
        2: Emojis.GREEN_2,
        3: Emojis.GREEN_3,
        4: Emojis.GREEN_4,
        5: Emojis.GREEN_5,
        6: Emojis.GREEN_6,
        7: Emojis.GREEN_7,
        8: Emojis.GREEN_8,
        9: Emojis.GREEN_9,
        CardType.DRAW_TWO: Emojis.GREEN_DRAW_2,
        CardType.REVERSE: Emojis.GREEN_REVERSE,
        CardType.SKIP: Emojis.GREEN_SKIP,
    },
    CardColor.YELLOW: {
        0: Emojis.YELLOW_0,
        1: Emojis.YELLOW_1,
        2: Emojis.YELLOW_2,
        3: Emojis.YELLOW_3,
        4: Emojis.YELLOW_4,
        5: Emojis.YELLOW_5,
        6: Emojis.YELLOW_6,
        7: Emojis.YELLOW_7,
        8: Emojis.YELLOW_8,
        9: Emojis.YELLOW_9,
        CardType.DRAW_TWO: Emojis.YELLOW_DRAW_2,
        CardType.REVERSE: Emojis.YELLOW_REVERSE,
        CardType.SKIP: Emojis.YELLOW_SKIP,
    },
    CardColor.WILD: {
        CardType.WILD: Emojis.WILD,
        CardType.DRAW_FOUR: Emojis.WILD_DRAW_4,
    }
}

def get_card_emoji(card: Card) -> str:
    key = card.value if card.type == CardType.NUMBER else card.type
    return CARD_EMOJIS[card.color][key]