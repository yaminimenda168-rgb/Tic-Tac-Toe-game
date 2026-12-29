 
import random


class Player:
    def __init__(self, name, symbol):
        self.name = name
        self.symbol = symbol


class HumanPlayer(Player):
    pass


class ComputerPlayer(Player):
    pass


class Board:

    WINNING_PATTERNS = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],
        [0, 3, 6], [1, 4, 7], [2, 5, 8],
        [0, 4, 8], [2, 4, 6]
    ]

    def __init__(self):
        self.tiles = [""] * 9

    def is_valid_move(self, position):
        return (
            isinstance(position, int)
            and 0 <= position <= 8
            and self.tiles[position] == ""
        )

    def update_board(self, position, symbol):
        if self.is_valid_move(position):
            self.tiles[position] = symbol
            return True
        return False

    def check_win(self, symbol):
        return any(
            all(self.tiles[i] == symbol for i in pattern)
            for pattern in self.WINNING_PATTERNS
        )

    def is_draw(self):
        return all(tile != "" for tile in self.tiles)


class Game:

    def __init__(self, mode="two", name_x="Player 1",
                 name_o="Player 2"):

        self.board = Board()
        self.mode = mode

        self.players = [
            HumanPlayer(name_x, "X"),
            HumanPlayer(name_o, "O")
            if mode == "two"
            else ComputerPlayer("Computer", "O")
        ]

        self.turn = 0
        self.status = "playing"
        self.winner = None

        self.scores = {
            "X": 0,
            "O": 0,
            "draw": 0
        }

    def check_result(self):
        symbol = self.players[self.turn].symbol

        if self.board.check_win(symbol):
            self.status = "won"
            self.winner = self.players[self.turn].name
            self.scores[symbol] += 1

        elif self.board.is_draw():
            self.status = "draw"
            self.scores["draw"] += 1

    def make_move(self, position):
        if self.status != "playing":
            return False, "Game is over!"

        player = self.players[self.turn]

        if isinstance(player, ComputerPlayer):
            return False, "Wait for computer!"

        if not self.board.update_board(position, player.symbol):
            return False, "Invalid position!"

        self.check_result()

        if self.status == "playing":
            self.turn = 1 - self.turn

        return True, "Move successful!"

    def computer_move(self):
        if self.status != "playing" or self.turn != 1:
            return

        symbol = "O"
        opponent = "X"

        available = [
            i for i, tile in enumerate(self.board.tiles)
            if tile == ""
        ]

        # Try to win
        for position in available:
            self.board.tiles[position] = symbol

            if self.board.check_win(symbol):
                self.check_result()
                return

            self.board.tiles[position] = ""

        # Block the opponent
        for position in available:
            self.board.tiles[position] = opponent
            winning = self.board.check_win(opponent)
            self.board.tiles[position] = ""

            if winning:
                self.board.update_board(position, symbol)
                self.finish_computer_turn()
                return

        # Choose center or corner
        if 4 in available:
            position = 4
        else:
            corners = [
                i for i in [0, 2, 6, 8]
                if i in available
            ]
            position = random.choice(corners or available)

        self.board.update_board(position, symbol)
        self.finish_computer_turn()

    def finish_computer_turn(self):
        self.check_result()

        if self.status == "playing":
            self.turn = 0

    def to_dict(self):
        return {
            "tiles": self.board.tiles,
            "mode": self.mode,
            "turn": self.turn,
            "status": self.status,
            "winner": self.winner,
            "scores": self.scores,
            "player_names": [
                player.name for player in self.players
            ]
        }

    @classmethod
    def from_dict(cls, data):
        names = data.get("player_names", ["Player 1", "Player 2"])

        game = cls(
            data["mode"],
            names[0],
            names[1]
        )

        game.board.tiles = data["tiles"]
        game.turn = data["turn"]
        game.status = data["status"]
        game.winner = data["winner"]
        game.scores = data["scores"]

        return game
