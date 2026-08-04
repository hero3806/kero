import discord
from discord.utils import MISSING

from cogs.Games.typing import Types

from .enum import PieceEnum
from .enum import PieceColor
from .enum import Piece

from structs.emojis import Emojis



class Chess:
    BOARD_SIZE = 5
    
    def __init__(self, white_player: Types.Player, black_player: Types.Player):
        self.white_player = white_player
        self.black_player = black_player
        self.turn = PieceColor.WHITE
        
        self.board: list[list[Piece | None]] = [
            [
                Piece(PieceEnum.KING, PieceColor.BLACK),
                Piece(PieceEnum.QUEEN, PieceColor.BLACK),
                Piece(PieceEnum.BISHOP, PieceColor.BLACK),
                Piece(PieceEnum.KNIGHT, PieceColor.BLACK),
                Piece(PieceEnum.ROOK, PieceColor.BLACK),
            ],
            [Piece(PieceEnum.PAWN, PieceColor.BLACK) for _ in range(5)],
            [None, None, None, None, None],
            [Piece(PieceEnum.PAWN, PieceColor.WHITE) for _ in range(5)],
            [
                Piece(PieceEnum.ROOK, PieceColor.WHITE),
                Piece(PieceEnum.KNIGHT, PieceColor.WHITE),
                Piece(PieceEnum.BISHOP, PieceColor.WHITE),
                Piece(PieceEnum.QUEEN, PieceColor.WHITE),
                Piece(PieceEnum.KING, PieceColor.WHITE),
            ],
        ]
        
        self.view : discord.ui.View = None
        self.buttons: list[list[BoardButton | None]] = [
            [None, None, None, None, None] for _ in range(5)
        ]

        self.start_row: int | None = None
        self.start_col: int | None = None
        
        self.end_row: int | None = None
        self.end_col: int | None = None
        
        self.board_message: discord.Message = None
        
    @property
    def current_player(self) -> Types.Player:
        return (
            self.white_player
            if self.turn == PieceColor.WHITE
            else self.black_player
        )

    def switch_turn(self):
        self.turn = (
            PieceColor.BLACK
            if self.turn == PieceColor.WHITE
            else PieceColor.WHITE
        )
        
        self.start_row = None
        self.start_col = None
        
        self.end_row = None
        self.end_col = None
    
    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE

    def clear_path(
        self,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> bool:
        row_step = (end_row > start_row) - (end_row < start_row)
        col_step = (end_col > start_col) - (end_col < start_col)

        row = start_row + row_step
        col = start_col + col_step

        while (row, col) != (end_row, end_col):
            if self.board[row][col] is not None:
                return False

            row += row_step
            col += col_step

        return True
    
    def is_pseudo_legal_move(
        self,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> bool:
        if not self.in_bounds(end_row, end_col):
            return False
        if not (
            self.in_bounds(start_row, start_col)
            and self.in_bounds(end_row, end_col)
        ):
            return False

        if (start_row, start_col) == (end_row, end_col):
            return False

        piece = self.board[start_row][start_col]
        target = self.board[end_row][end_col]

        if piece is None:
            return False

        # Cannot capture your own piece & cannot capture king.
        if target is not None:
            
            if target.color == piece.color:
                return False
        
            if target.piece == PieceEnum.KING:
                return False

        row_delta = end_row - start_row
        col_delta = end_col - start_col
        abs_row = abs(row_delta)
        abs_col = abs(col_delta)

        if piece.piece == PieceEnum.PAWN:
            direction = -1 if piece.color == PieceColor.WHITE else 1
            starting_row = 3 if piece.color == PieceColor.WHITE else 1

            # Move forward one square.
            if col_delta == 0 and row_delta == direction and target is None:
                return True

            # Move forward two squares from its starting rank.
            if (
                col_delta == 0
                and row_delta == direction * 2
                and start_row == starting_row
                and target is None
                and self.board[start_row + direction][start_col] is None
            ):
                return True

            # Capture diagonally.
            return (
                abs_col == 1
                and row_delta == direction
                and target is not None
            )

        if piece.piece == PieceEnum.KNIGHT:
            return (abs_row, abs_col) in {(1, 2), (2, 1)}

        if piece.piece == PieceEnum.KING:
            return max(abs_row, abs_col) == 1

        if piece.piece == PieceEnum.ROOK:
            return (
                (row_delta == 0 or col_delta == 0)
                and self.clear_path(start_row, start_col, end_row, end_col)
            )

        if piece.piece == PieceEnum.BISHOP:
            return (
                abs_row == abs_col
                and self.clear_path(start_row, start_col, end_row, end_col)
            )

        if piece.piece == PieceEnum.QUEEN:
            is_straight = row_delta == 0 or col_delta == 0
            is_diagonal = abs_row == abs_col

            return (
                (is_straight or is_diagonal)
                and self.clear_path(start_row, start_col, end_row, end_col)
            )

        return False
    
    def king_position(self, color: PieceColor) -> tuple[int, int] | None:
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                piece = self.board[row][col]

                if (
                    piece is not None
                    and piece.piece == PieceEnum.KING
                    and piece.color == color
                ):
                    return row, col

        return None


    def attacks_square(
        self,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> bool:
        piece = self.board[start_row][start_col]

        if piece is None:
            return False

        row_delta = end_row - start_row
        col_delta = end_col - start_col
        abs_row = abs(row_delta)
        abs_col = abs(col_delta)

        if piece.piece == PieceEnum.PAWN:
            direction = -1 if piece.color == PieceColor.WHITE else 1
            return abs_col == 1 and row_delta == direction

        if piece.piece == PieceEnum.KNIGHT:
            return (abs_row, abs_col) in {(1, 2), (2, 1)}

        if piece.piece == PieceEnum.KING:
            return max(abs_row, abs_col) == 1

        is_straight = (row_delta == 0) != (col_delta == 0)
        is_diagonal = abs_row == abs_col

        if piece.piece == PieceEnum.ROOK:
            return is_straight and self.clear_path(
                start_row, start_col, end_row, end_col
            )

        if piece.piece == PieceEnum.BISHOP:
            return is_diagonal and self.clear_path(
                start_row, start_col, end_row, end_col
            )

        if piece.piece == PieceEnum.QUEEN:
            return (is_straight or is_diagonal) and self.clear_path(
                start_row, start_col, end_row, end_col
            )

        return False


    def is_in_check(self, color: PieceColor) -> bool:
        king = self.king_position(color)

        if king is None:
            return True

        king_row, king_col = king
        opponent = (
            PieceColor.BLACK
            if color == PieceColor.WHITE
            else PieceColor.WHITE
        )

        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):
                piece = self.board[row][col]

                if (
                    piece is not None
                    and piece.color == opponent
                    and self.attacks_square(row, col, king_row, king_col)
                ):
                    return True

        return False


    def would_leave_king_in_check(
        self,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> bool:
        moving_piece = self.board[start_row][start_col]
        captured_piece = self.board[end_row][end_col]

        self.board[end_row][end_col] = moving_piece
        self.board[start_row][start_col] = None

        is_checked = self.is_in_check(moving_piece.color)

        self.board[start_row][start_col] = moving_piece
        self.board[end_row][end_col] = captured_piece

        return is_checked
    
    def is_legal_move(
        self,
        start_row: int,
        start_col: int,
        end_row: int,
        end_col: int,
    ) -> bool:
        if not self.is_pseudo_legal_move(
            start_row,
            start_col,
            end_row,
            end_col,
        ):
            return False

        return not self.would_leave_king_in_check(
            start_row,
            start_col,
            end_row,
            end_col,
        )
        
    def has_legal_move(self, color: PieceColor) -> bool:
        for start_row in range(self.BOARD_SIZE):
            for start_col in range(self.BOARD_SIZE):
                piece = self.board[start_row][start_col]

                if piece is None or piece.color != color:
                    continue

                for end_row in range(self.BOARD_SIZE):
                    for end_col in range(self.BOARD_SIZE):
                        if self.is_legal_move(
                            start_row,
                            start_col,
                            end_row,
                            end_col,
                        ):
                            return True

        return False


    def is_checkmate(self, color: PieceColor) -> bool:
        return self.is_in_check(color) and not self.has_legal_move(color)


    def is_stalemate(self, color: PieceColor) -> bool:
        return not self.is_in_check(color) and not self.has_legal_move(color)
    
    def get_king_square_button(self, color: PieceColor) -> "BoardButton":
        row, col = self.king_position(color)
        return self.buttons[row][col]
    
    def reset_board_styles(self):
        for row in self.buttons:
            for button in row:
                button.style = button.get_color(
                    button.board_row,
                    button.board_col,
                )
                    
    def promote_piece(self, inter: discord.Interaction, piece: Piece, piece_row, piece_col):
        self.board[piece_row, piece_col] = piece
        button : BoardButton = self.buttons[piece_row, piece_col]
        button.piece = piece
        button.emoji = button.get_piece_emoji(piece)
        
    def move(self):
        if not self.is_legal_move(
            self.start_row,
            self.start_col,
            self.end_row,
            self.end_col,
        ):
            return False

        piece = self.board[self.start_row][self.start_col]

        self.board[self.end_row][self.end_col] = piece
        self.board[self.start_row][self.start_col] = None

        initial : BoardButton = self.buttons[self.start_row][self.start_col]
        target : BoardButton = self.buttons[self.end_row][self.end_col]

        target.piece = initial.piece
        target.emoji = initial.emoji
        target.style = target.get_color(self.end_row, self.end_col)

        initial.piece = None
        initial.emoji = None
        initial.style = initial.get_color(self.start_row, self.start_col)

        return True
    
    def populate(self):
        self.view = discord.ui.View(timeout=None)
        
        for row in range(self.BOARD_SIZE):
            for column in range(self.BOARD_SIZE):
                piece = self.board[row][column]
                button = BoardButton(self, row, column, piece)
                self.buttons[row][column] = button
                self.view.add_item(button)
           
        return self.view

class PromotionChooser(discord.ui.Select):
    def __init__(self, game: Chess, piece_row: int, piece_col: int, color: PieceColor):
        super().__init__(
            placeholder="Select a piece for promotion.",
            options=[
                discord.SelectOption(emoji=Emojis.WHITE_QUEEN, label="Queen", description="A combination of the Rook and Bishop!", value="QUEEN"),
                discord.SelectOption(emoji=Emojis.WHITE_ROOK, label="Rook", description="Goes in straight lines across the board!", value="ROOK"),
                discord.SelectOption(emoji=Emojis.WHITE_BISHOP, label="Bishop", description="Goes diagonaly across the board!", value="BISHOP"),
                discord.SelectOption(emoji=Emojis.WHITE_KNIGHT, label="Knight", description="Goes in 'L' shaped moves & can go through pieces!", value="KNIGHT")
            ],
        )
        
        self.game = game
        self.piece_row = piece_row
        self.piece_col = piece_col
        self.color = color
        
    async def callback(self, inter: discord.Interaction):
        piece_type = PieceEnum[self.values[0]]
        promoted_piece = Piece(piece_type, self.color)

        self.game.promote_piece(
            promoted_piece,
            self.piece_row,
            self.piece_col,
        )

        self.game.switch_turn()
        self.game.reset_board_styles()

        # Close the private promotion menu.
        await inter.response.edit_message(
            content="Pawn promoted!",
            view=None,
        )

        # Update the public chessboard separately.
        emoji = (
            Emojis.WHITE_KING
            if self.game.turn == PieceColor.WHITE
            else Emojis.BLACK_KING
        )

        await self.game.board_message.edit(
            content=f"{emoji} {self.game.current_player.mention}'s turn.",
            view=self.game.view,
        )
        

class BoardButton(discord.ui.Button):
    def __init__(self, game: Chess, row, col, piece_object: Piece | None):
        emoji = self.get_piece_emoji(piece_object)
        style = self.get_color(row, col)

        super().__init__(
            label="\u200b",
            emoji=emoji,
            style=style,
            row=row,
        )

        self.game = game
        self.board_row = row
        self.board_col = col
        self.piece = piece_object
    

    @staticmethod
    def get_piece_emoji(piece_object: Piece | None):
        if not piece_object: return None
        
        piece = piece_object.piece
        color = piece_object.color
        
        
        if piece == PieceEnum.PAWN: return Emojis.WHITE_PAWN if color == PieceColor.WHITE else Emojis.BLACK_PAWN
        if piece == PieceEnum.KNIGHT: return Emojis.WHITE_KNIGHT if color == PieceColor.WHITE else Emojis.BLACK_KNIGHT
        if piece == PieceEnum.BISHOP: return Emojis.WHITE_BISHOP if color == PieceColor.WHITE else Emojis.BLACK_BISHOP
        if piece == PieceEnum.ROOK: return Emojis.WHITE_ROOK if color == PieceColor.WHITE else Emojis.BLACK_ROOK
        if piece == PieceEnum.QUEEN: return Emojis.WHITE_QUEEN if color == PieceColor.WHITE else Emojis.BLACK_QUEEN
        if piece == PieceEnum.KING: return Emojis.WHITE_KING if color == PieceColor.WHITE else Emojis.BLACK_KING
    
    @staticmethod
    def get_color(row: int, col: int) -> discord.ButtonStyle:
        return (
            discord.ButtonStyle.gray
            if (row + col) % 2 == 0
            else discord.ButtonStyle.green
        )
        
    async def edit_message(self, inter: discord.Interaction):
        emoji = Emojis.WHITE_KING if self.game.current_player.id == self.game.white_player.id else Emojis.BLACK_KING
        message = f"{emoji} {self.game.current_player.mention}'s turn."
        if self.game.is_checkmate(self.game.turn):
            message = f"## {emoji} Checkmate — {self.game.current_player.mention} loses!\naura loss"

            for row in self.game.buttons:
                for button in row:
                    button.disabled = True

        elif self.game.is_stalemate(self.game.turn):
            message = "## 🤝 Stalemate — the game is a draw!1\nyall suck lowk"

            for row in self.game.buttons:
                for button in row:
                    button.disabled = True

        else:
            message = f"{emoji} {self.game.current_player.mention}'s turn."

            if self.game.is_in_check(self.game.turn):
                message += f"\n**⚠️ {self.game.current_player.mention} is in check!**"

                king_square = self.game.get_king_square_button(self.game.turn)
                king_square.style = discord.ButtonStyle.danger

        message += (
            f"\n`{self.game.white_player.display_name} [W] vs. "
            f"{self.game.black_player.display_name} [B]`"
        )
        
        await inter.response.edit_message(
            content=message,
            view=self.game.view,
        )
        
    async def callback(self, inter: discord.Interaction):
        game = self.game
        
        if inter.user.id != game.current_player.id:
            await inter.response.send_message(
                f"It is {game.current_player.mention}'s turn.",
                ephemeral=True,
            )
            return
        

        if game.start_row is None or game.start_col is None:
            clicked_piece = game.board[self.board_row][self.board_col]
            if clicked_piece is None:
                await inter.response.send_message(
                    "Choose a piece first.",
                    ephemeral=True,
                )
                return
            
            if clicked_piece.color != game.turn:
                await inter.response.send_message(
                    "This is not your piece.",
                    ephemeral=True
                )
                return
        

            game.start_row = self.board_row
            game.start_col = self.board_col
            self.style = discord.ButtonStyle.primary

            await inter.response.edit_message(view=game.view)
            return
        
        if game.start_row == self.board_row and game.start_col == self.board_col:
            game.start_row = None
            game.start_col = None
            
            self.style = self.get_color(self.board_row, self.board_col)
            await inter.response.edit_message(view=game.view)
            return
            
        game.end_row = self.board_row
        game.end_col = self.board_col

        if not game.move():
            await inter.response.send_message(
                "That is not a legal move.",
                ephemeral=True,
            )
            return

        moved_piece = game.board[game.end_row][game.end_col]

        if (
            moved_piece.piece == PieceEnum.PAWN
            and game.end_row in {0, game.BOARD_SIZE - 1}
        ):
            promotion_view = discord.ui.View(timeout=60)
            promotion_view.add_item(
                PromotionChooser(
                    game,
                    game.end_row,
                    game.end_col,
                    moved_piece.color,
                )
            )

            game.board_message = inter.message
            await inter.response.edit_message(
                content="Choose a piece to promote your pawn to.",
                view=game.view,
            )
            await inter.followup.send(
                "Choose your promotion:",
                view=promotion_view,
                ephemeral=True,
            )
            return
        
        game.switch_turn()
        game.reset_board_styles()
        
        await self.edit_message(inter, game)