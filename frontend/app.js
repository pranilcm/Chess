const API_URL = 'http://localhost:8000';
let currentGameId = null;
let board = null;
let game = null;
let whiteType = 'human';
let blackType = 'human';
let autoPlayInterval = null;
let moveDelay = 2000; // milliseconds
const AI_MOVE_RETRY_DELAY_MS = 1200;
const AI_MOVE_MAX_RETRIES = 2;

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

async function parseErrorResponse(response, fallbackMessage) {
    try {
        const error = await response.json();
        return error.detail || fallbackMessage;
    } catch (_) {
        return fallbackMessage;
    }
}

function shouldRetryAIRequest(status) {
    return status === 403 || status === 429 || status >= 500;
}

function isAITurn(gameState) {
    if (!gameState || !gameState.current_turn) {
        return false;
    }

    return gameState.current_turn === 'white'
        ? whiteType !== 'human'
        : blackType !== 'human';
}

function isClientGameOver() {
    if (!game) {
        return false;
    }

    if (typeof game.isGameOver === 'function') {
        return game.isGameOver();
    }

    if (typeof game.game_over === 'function') {
        return game.game_over();
    }

    return false;
}

function syncTurnControls(gameState) {
    const aiControls = document.querySelector('.ai-controls');
    const moveInput = document.querySelector('.move-input');
    const aiMoveBtn = document.getElementById('aiMoveBtn');
    const autoPlayBtn = document.getElementById('autoPlayBtn');
    const isGameOver = Boolean(gameState?.is_game_over);
    const hasAnyAI = whiteType !== 'human' || blackType !== 'human';
    const aiTurn = isAITurn(gameState);

    aiControls.style.display = hasAnyAI ? 'flex' : 'none';
    moveInput.style.display = hasAnyAI && aiTurn ? 'none' : 'flex';

    if (aiMoveBtn) {
        aiMoveBtn.disabled = isGameOver || !aiTurn;
    }

    if (autoPlayBtn) {
        autoPlayBtn.disabled = isGameOver || !aiTurn;
    }
}

async function fetchAIMoveWithRetry(gameId, maxRetries = AI_MOVE_MAX_RETRIES) {
    let lastError = null;

    for (let attempt = 0; attempt <= maxRetries; attempt++) {
        const response = await fetch(`${API_URL}/game/${gameId}/ai-move`, {
            method: 'POST'
        });

        if (response.ok) {
            return response.json();
        }

        const errorMessage = await parseErrorResponse(response, 'Failed to get AI move');
        lastError = new Error(errorMessage);

        if (attempt === maxRetries || !shouldRetryAIRequest(response.status)) {
            throw lastError;
        }

        await sleep(AI_MOVE_RETRY_DELAY_MS * (attempt + 1));
    }

    throw lastError || new Error('Failed to get AI move');
}

// Initialize the chess board
function initBoard(fen = 'start') {
    const config = {
        draggable: false,
        position: fen,
        pieceTheme: 'https://chessboardjs.com/img/chesspieces/wikipedia/{piece}.png'
    };

    if (board === null) {
        board = Chessboard('board', config);
    } else {
        board.position(fen);
    }

    // Initialize chess.js for client-side validation
    game = new Chess(fen === 'start' ? undefined : fen);
}

// Create a new game
async function createNewGame() {
    const whitePlayer = document.getElementById('whitePlayer').value.trim();
    const blackPlayer = document.getElementById('blackPlayer').value.trim();
    whiteType = document.getElementById('whiteType').value;
    blackType = document.getElementById('blackType').value;
    moveDelay = parseFloat(document.getElementById('moveDelay').value) * 1000;

    if (!whitePlayer || !blackPlayer) {
        showError('Please enter both player names');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/game/new`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                white_player: whitePlayer,
                black_player: blackPlayer,
                white_type: whiteType,
                black_type: blackType
            })
        });

        if (!response.ok) {
            throw new Error('Failed to create game');
        }

        const data = await response.json();
        currentGameId = data.game_id;

        // Update UI
        document.getElementById('newGameSection').style.display = 'none';
        document.getElementById('gameSection').style.display = 'block';
        document.getElementById('whitePlayerName').textContent = `${data.white_player} (${whiteType.toUpperCase()})`;
        document.getElementById('blackPlayerName').textContent = `${data.black_player} (${blackType.toUpperCase()})`;
        document.getElementById('gameId').textContent = data.game_id;

        // Initialize board
        initBoard(data.current_fen);
        updateGameState(data);

        // Show/hide controls based on player types
        syncTurnControls(data);

        clearError();
    } catch (error) {
        showError(`Error creating game: ${error.message}`);
    }
}

// Make a move
async function makeMove() {
    const moveInput = document.getElementById('moveInput').value.trim();

    if (!moveInput) {
        showError('Please enter a move');
        return;
    }

    if (!currentGameId) {
        showError('No active game');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/game/${currentGameId}/move`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                move: moveInput
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Invalid move');
        }

        const data = await response.json();

        // Update board position
        board.position(data.current_fen);
        game.load(data.current_fen);

        // Update game state
        updateGameState(data);

        // Clear input
        document.getElementById('moveInput').value = '';

        // Hide legal moves
        document.getElementById('legalMoves').style.display = 'none';

        clearError();
    } catch (error) {
        showError(`Error making move: ${error.message}`);
    }
}

// Show legal moves
async function showLegalMoves() {
    if (!currentGameId) {
        showError('No active game');
        return;
    }

    try {
        const response = await fetch(`${API_URL}/game/${currentGameId}/legal-moves`);

        if (!response.ok) {
            throw new Error('Failed to get legal moves');
        }

        const data = await response.json();

        const legalMovesDiv = document.getElementById('legalMoves');
        const legalMovesList = document.getElementById('legalMovesList');

        legalMovesList.innerHTML = '';

        data.legal_moves.forEach(move => {
            const moveElement = document.createElement('div');
            moveElement.className = 'legal-move-item';
            moveElement.textContent = move;
            moveElement.onclick = () => {
                document.getElementById('moveInput').value = move;
                makeMove();
            };
            legalMovesList.appendChild(moveElement);
        });

        legalMovesDiv.style.display = 'block';
        clearError();
    } catch (error) {
        showError(`Error getting legal moves: ${error.message}`);
    }
}

// Update game state in UI
function updateGameState(data) {
    document.getElementById('currentTurn').textContent = data.current_turn.charAt(0).toUpperCase() + data.current_turn.slice(1);
    document.getElementById('gameStatus').textContent = data.is_game_over ? `Game Over - ${data.result}` : 'Active';

    // Update moves history
    const movesHistory = document.getElementById('movesHistory');
    movesHistory.innerHTML = '';

    data.moves.forEach((move, index) => {
        const moveElement = document.createElement('div');
        moveElement.className = 'move-item';

        const moveNumber = document.createElement('div');
        moveNumber.className = 'move-number';
        moveNumber.textContent = `${Math.floor(index / 2) + 1}.${index % 2 === 0 ? '' : '..'}`;

        const moveNotation = document.createElement('div');
        moveNotation.className = 'move-notation';
        moveNotation.textContent = move;

        moveElement.appendChild(moveNumber);
        moveElement.appendChild(moveNotation);
        movesHistory.appendChild(moveElement);
    });

    // Disable move input if game is over
    if (data.is_game_over) {
        document.getElementById('moveInput').disabled = true;
        document.querySelector('.btn-success').disabled = true;
        document.querySelector('.btn-info').disabled = true;
    }

    syncTurnControls(data);
}

// Reset game
async function resetGame() {
    stopAutoPlay();

    // Delete the game on the backend before clearing local state
    const gameIdToDelete = currentGameId;
    if (gameIdToDelete) {
        try {
            await fetch(`${API_URL}/game/${gameIdToDelete}`, { method: 'DELETE' });
        } catch (_) {
            // Best-effort: ignore network errors during cleanup
        }
    }

    currentGameId = null;
    board = null;
    game = null;
    whiteType = 'human';
    blackType = 'human';

    document.getElementById('gameSection').style.display = 'none';
    document.getElementById('newGameSection').style.display = 'block';
    document.getElementById('moveInput').disabled = false;
    document.querySelector('.btn-success').disabled = false;
    document.querySelector('.btn-info').disabled = false;
    document.getElementById('legalMoves').style.display = 'none';
    document.getElementById('aiReasoning').style.display = 'none';
    document.getElementById('autoPlayBtn').disabled = false;
    document.getElementById('aiMoveBtn').disabled = false;

    clearError();
}

// Error handling
function showError(message) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = message;
    errorDiv.classList.add('show');

    setTimeout(() => {
        clearError();
    }, 5000);
}

function clearError() {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = '';
    errorDiv.classList.remove('show');
}

// Make an AI move
async function makeAIMove() {
    if (!currentGameId) {
        showError('No active game');
        return;
    }

    if (!isAITurn({
        current_turn: game.turn() === 'w' ? 'white' : 'black',
        is_game_over: isClientGameOver()
    })) {
        showError('It is a human turn. Make a manual move first.');
        return null;
    }

    try {
        const data = await fetchAIMoveWithRetry(currentGameId);

        // Update board position
        board.position(data.game_state.current_fen);
        game.load(data.game_state.current_fen);

        // Display AI reasoning and thinking
        displayAIReasoning(data.move, data.reasoning, data.game_state, data.thinking);

        // Update game state
        updateGameState(data.game_state);

        clearError();

        return data.game_state;

    } catch (error) {
        showError(`Error getting AI move: ${error.message}`);
        stopAutoPlay();
        return null;
    }
}

// Display AI reasoning and thinking
function displayAIReasoning(move, reasoning, gameState, thinking) {
    const aiReasoningDiv = document.getElementById('aiReasoning');
    const reasoningPlayer = document.getElementById('reasoningPlayer');
    const reasoningMove = document.getElementById('reasoningMove');
    const reasoningText = document.getElementById('reasoningText');
    const thinkingSection = document.getElementById('thinkingSection');
    const thinkingText = document.getElementById('thinkingText');
    const thinkingContent = document.getElementById('thinkingContent');
    const thinkingToggle = document.getElementById('thinkingToggle');

    // Determine which player just moved (opposite of current turn)
    const playerName = gameState.current_turn === 'white' ?
        `${gameState.black_player} (${blackType.toUpperCase()})` :
        `${gameState.white_player} (${whiteType.toUpperCase()})`;

    reasoningPlayer.textContent = `${playerName} played:`;
    reasoningMove.textContent = move;
    reasoningText.textContent = reasoning;

    // Display thinking content if available
    if (thinking) {
        thinkingText.textContent = thinking;
        thinkingSection.style.display = 'block';
        // Reset to collapsed state
        thinkingContent.style.display = 'none';
        thinkingToggle.textContent = 'Show';
    } else {
        thinkingSection.style.display = 'none';
    }

    aiReasoningDiv.style.display = 'block';

    // Scroll to reasoning
    aiReasoningDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Toggle thinking content visibility
function toggleThinking() {
    const thinkingContent = document.getElementById('thinkingContent');
    const thinkingToggle = document.getElementById('thinkingToggle');

    if (thinkingContent.style.display === 'none') {
        thinkingContent.style.display = 'block';
        thinkingToggle.textContent = 'Hide';
    } else {
        thinkingContent.style.display = 'none';
        thinkingToggle.textContent = 'Show';
    }
}

// Start auto-play
let autoPlayActive = false;
let autoPlayInFlight = false;

async function startAutoPlay() {
    if (!currentGameId) {
        showError('No active game');
        return;
    }

    if (!isAITurn({
        current_turn: game.turn() === 'w' ? 'white' : 'black',
        is_game_over: isClientGameOver()
    })) {
        showError('Auto-play can only continue when it is an AI turn.');
        return;
    }

    // Update button states
    document.getElementById('autoPlayBtn').style.display = 'none';
    document.getElementById('stopAutoPlayBtn').style.display = 'inline-block';
    document.getElementById('aiMoveBtn').disabled = true;

    autoPlayActive = true;

    // Function to make a move and schedule the next one
    const playNextMove = async () => {
        if (!autoPlayActive || autoPlayInFlight) {
            return;
        }

        try {
            // Get current game state
            const gameResponse = await fetch(`${API_URL}/game/${currentGameId}`);
            const gameData = await gameResponse.json();

            // Check if game is over
            if (gameData.is_game_over) {
                stopAutoPlay();
                return;
            }

            // Make AI move, guarded against concurrent calls
            autoPlayInFlight = true;
            const result = await makeAIMove();
            autoPlayInFlight = false;

            // If move was successful and game is not over, schedule next move
            if (result && !result.is_game_over && autoPlayActive) {
                autoPlayInterval = setTimeout(playNextMove, moveDelay);
            } else if (result && result.is_game_over) {
                stopAutoPlay();
            }

        } catch (error) {
            autoPlayInFlight = false;
            showError(`Auto-play error: ${error.message}`);
            stopAutoPlay();
        }
    };

    // Start the first move immediately
    playNextMove();
}

// Stop auto-play
function stopAutoPlay() {
    autoPlayActive = false;
    autoPlayInFlight = false;

    if (autoPlayInterval !== null) {
        clearTimeout(autoPlayInterval);
        autoPlayInterval = null;
    }

    document.getElementById('autoPlayBtn').style.display = 'inline-block';
    document.getElementById('stopAutoPlayBtn').style.display = 'none';
    document.getElementById('aiMoveBtn').disabled = false;
}

// Allow Enter key to submit moves
document.addEventListener('DOMContentLoaded', function() {
    const moveInput = document.getElementById('moveInput');
    if (moveInput) {
        moveInput.addEventListener('keypress', function(event) {
            if (event.key === 'Enter') {
                makeMove();
            }
        });
    }
});
