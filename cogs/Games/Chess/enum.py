from dataclasses import dataclass
from enum import Enum, IntEnum


class PieceEnum(IntEnum):
    PAWN = 1
    KNIGHT = 2
    BISHOP = 3
    ROOK = 4
    QUEEN = 5
    KING = 6


class PieceColor(Enum):
    WHITE = "white"
    BLACK = "black"


@dataclass
class Piece:
    piece: PieceEnum
    color: PieceColor
    
    @property
    def name(self):
        return PieceEnum(self.piece).name