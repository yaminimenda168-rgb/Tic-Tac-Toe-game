 
from flask import Flask, render_template, request, jsonify, session
from game import Game

app = Flask(__name__)
app.secret_key = "tic-tac-toe-secret-key"


def get_game():
    if "game" not in session:
        session["game"] = Game().to_dict()

    return Game.from_dict(session["game"])


def save_game(game):
    session["game"] = game.to_dict()


def game_response(game, message=""):
    player = game.players[game.turn]

    return jsonify({
        "board": game.board.tiles,
        "turn": player.name,
        "symbol": player.symbol,
        "status": game.status,
        "winner": game.winner,
        "scores": game.scores,
        "mode": game.mode,
        "playerX": game.players[0].name,
        "playerO": game.players[1].name,
        "message": message
    })


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/start", methods=["POST"])
def start_game():
    data = request.get_json() or {}

    mode = data.get("mode", "two")

    if mode not in ["two", "computer"]:
        return jsonify({"error": "Invalid game mode"}), 400

    name_x = str(data.get("nameX", "")).strip()[:15]
    name_o = str(data.get("nameO", "")).strip()[:15]

    if not name_x:
        return jsonify({"error": "Please enter Player 1 name"}), 400

    if mode == "two" and not name_o:
        return jsonify({"error": "Please enter Player 2 name"}), 400

    if mode == "computer":
        name_o = "Computer"

    old_scores = get_game().scores

    game = Game(mode, name_x, name_o)
    game.scores = old_scores

    save_game(game)

    return game_response(game, "Game started! Good luck!")


@app.route("/api/state")
def get_state():
    game = get_game()
    return game_response(game)


@app.route("/api/move", methods=["POST"])
def make_move():
    game = get_game()
    data = request.get_json() or {}

    position = data.get("position")

    if type(position) is not int:
        return jsonify({"error": "Invalid position"}), 400

    success, message = game.make_move(position)

    if not success:
        return game_response(game, message)

    if game.status == "playing" and game.mode == "computer":
        game.computer_move()

    save_game(game)

    return game_response(game, message)


@app.route("/api/reset", methods=["POST"])
def reset_game():
    old_game = get_game()

    game = Game(
        old_game.mode,
        old_game.players[0].name,
        old_game.players[1].name
    )

    game.scores = old_game.scores

    save_game(game)

    return game_response(game, "Game restarted!")


if __name__ == "__main__":
    app.run(debug=True)
