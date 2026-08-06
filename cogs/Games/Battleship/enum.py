
from enum import IntEnum


# Long = 3 spaces long
# Medium = 2 spaces long
# Short = 1 spaces long
# Mine = 1 spaces long (takes away life)
class ItemEnum(IntEnum):
    BOMB = -1
    LONG = 1
    SHORT = 2
    MEDIUM = 3
    
SIZE_MAP = {
    ItemEnum.LONG: 3,
    ItemEnum.MEDIUM: 2,
    ItemEnum.SHORT: 1,
    ItemEnum.BOMB: 1
}

EMOJI_MAP = {
    ItemEnum.LONG: "🛳️",
    ItemEnum.MEDIUM: "⛴️",
    ItemEnum.SHORT: "🚢",
    ItemEnum.BOMB: "💣"
}