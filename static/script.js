 
const cells = document.querySelectorAll(".cell");

let selectedMode = "two";
let gameOver = true;
let gameStarted = false;


async function apiRequest(url, data) {
    const options = {
        method: data === undefined ? "GET" : "POST",
        headers: {
            "Content-Type": "application/json"
        }
    };

    if (data !== undefined) {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(url, options);
    const result = await response.json();

    if (!response.ok) {
        throw new Error(result.error || "Something went wrong");
    }

    return result;
}


// Select game mode
function selectMode(mode) {
    selectedMode = mode;

    document.getElementById("twoMode").classList.toggle(
        "active", mode === "two"
    );

    document.getElementById("computerMode").classList.toggle(
        "active", mode === "computer"
    );

    const nameO = document.getElementById("nameO");

    if (mode === "computer") {
        nameO.style.display = "none";
    } else {
        nameO.style.display = "block";
    }
}


// Display game
function renderGame(data) {
    gameStarted = true;
    gameOver = data.status !== "playing";

    cells.forEach((cell, index) => {
        const symbol = data.board[index];

        cell.textContent = symbol;
        cell.classList.toggle("o", symbol === "O");
        cell.disabled = gameOver || symbol !== "";
    });

    // Update scoreboard names
    document.getElementById("playerX").textContent =
        data.playerX + " (X)";

    document.getElementById("playerO").textContent =
        data.playerO + " (O)";

    // Update scores
    document.getElementById("scoreX").textContent = data.scores.X;
    document.getElementById("scoreO").textContent = data.scores.O;
    document.getElementById("scoreDraw").textContent =
        data.scores.draw;

    // Update turn and winner
    const status = document.getElementById("status");
    const message = document.getElementById("message");

    if (data.status === "won") {
        status.textContent = data.winner + " wins! 🏆";
        message.textContent = "Congratulations! 🎉";
    } else if (data.status === "draw") {
        status.textContent = "It's a Draw!";
        message.textContent = "Great game! Try again.";
    } else {
        status.textContent =
            data.turn + "'s Turn (" + data.symbol + ")";

        message.textContent = data.message || "Make your move!";
    }

    selectedMode = data.mode;
    selectMode(data.mode);
}


// Start game after entering names
async function startGame() {
    const nameX = document.getElementById("nameX").value.trim();
    const nameO = document.getElementById("nameO").value.trim();

    if (!nameX) {
        alert("Please enter Player 1 name!");
        return;
    }

    if (selectedMode === "two" && !nameO) {
        alert("Please enter Player 2 name!");
        return;
    }

    try {
        const data = await apiRequest("/api/start", {
            mode: selectedMode,
            nameX: nameX,
            nameO: nameO
        });

        renderGame(data);

    } catch (error) {
        alert(error.message);
    }
}


// Make a move
async function makeMove(position) {
    if (!gameStarted || gameOver) return;

    try {
        const data = await apiRequest("/api/move", {
            position: position
        });

        renderGame(data);

    } catch (error) {
        alert(error.message);
    }
}


// Restart current game
async function resetGame() {
    if (!gameStarted) {
        alert("Please start a game first!");
        return;
    }

    try {
        const data = await apiRequest("/api/reset", {});
        renderGame(data);

    } catch (error) {
        alert(error.message);
    }
}


// Board click events
cells.forEach((cell, index) => {
    cell.addEventListener("click", () => {
        makeMove(index);
    });
});


// Restore an existing game if available
async function loadGame() {
    try {
        const data = await apiRequest("/api/state");

        // Only restore a game if it has already been started
        if (
            data.playerX !== "Player 1" ||
            data.playerO !== "Player 2" ||
            data.board.some(cell => cell !== "")
        ) {
            renderGame(data);

            document.getElementById("nameX").value = data.playerX;
            document.getElementById("nameO").value =
                data.mode === "computer" ? "" : data.playerO;
        }
    } catch (error) {
        console.log(error.message);
    }
}

loadGame();
