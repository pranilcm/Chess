import asyncio
import logging
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator
import chess
from typing import Optional, List
from datetime import datetime, timedelta
from enum import Enum
from dotenv import load_dotenv
from ai.claude_player import ClaudePlayer
from ai.deepseek_player import DeepSeekPlayer
from ai.gemma3_player import Gemma3Player
from ai.phi4_player import Phi4Player
from ai.gpt_player import GPTPlayer
from ai.groq_player import GroqPlayer

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GAME_TTL_HOURS = 2
GAME_EVICTION_INTERVAL_SECONDS = 600  # run eviction every 10 minutes

# In-memory game storage (in production, use a database)
games = {}
games_lock = asyncio.Lock()


async def _evict_old_games():
    """Background task: remove games older than GAME_TTL_HOURS."""
    while True:
        await asyncio.sleep(GAME_EVICTION_INTERVAL_SECONDS)
        cutoff = datetime.now() - timedelta(hours=GAME_TTL_HOURS)
        async with games_lock:
            stale = [gid for gid, g in games.items() if g["created_at"] < cutoff]
            for gid in stale:
                del games[gid]
        if stale:
            logger.info("Evicted %d stale game(s): %s", len(stale), stale)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(_evict_old_games())
    try:
        yield
    finally:
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="Chess Game API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AI players
ai_players = {
    "claude": ClaudePlayer("Claude"),
    "groq-qwen": GroqPlayer("Groq Qwen", model="qwen/qwen3-32b", thinking=True, reasoning_effort="default"),
    "deepseek": DeepSeekPlayer("DeepSeek-R1"),
    "gemma3": Gemma3Player("Gemma3"),
    "phi4": Phi4Player("Phi4"),
    "gpt": GPTPlayer("GPT-4o"),
    "groq": GroqPlayer("Groq GPT-OSS", model="openai/gpt-oss-120b", thinking=True, reasoning_effort="low", max_tokens=2048),
}

class PlayerType(str, Enum):
    HUMAN = "human"
    CLAUDE = "claude"
    GROQ_QWEN = "groq-qwen"
    DEEPSEEK = "deepseek"
    GEMMA3 = "gemma3"
    PHI4 = "phi4"
    GPT = "gpt"
    GROQ = "groq"

class GameCreate(BaseModel):
    white_player: str
    black_player: str
    white_type: PlayerType = PlayerType.HUMAN
    black_type: PlayerType = PlayerType.HUMAN

    @field_validator("white_player", "black_player")
    @classmethod
    def validate_player_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Player name cannot be empty")
        if len(v) > 50:
            raise ValueError("Player name cannot exceed 50 characters")
        return v

class GameResponse(BaseModel):
    game_id: str
    white_player: str
    black_player: str
    white_type: Optional[PlayerType] = PlayerType.HUMAN
    black_type: Optional[PlayerType] = PlayerType.HUMAN
    moves: List[str]
    current_fen: str
    current_turn: str
    is_game_over: bool
    result: Optional[str] = None
    status: str

class MoveRequest(BaseModel):
    move: str

    @field_validator("move")
    @classmethod
    def validate_move(cls, v: str) -> str:
        v = v.strip()
        if not v or len(v) > 10:
            raise ValueError("Invalid move format")
        return v

class AIMoveResponse(BaseModel):
    move: str
    reasoning: str
    thinking: Optional[str] = None
    game_state: GameResponse

def _build_game_response(game_id: str, game: dict) -> GameResponse:
    board = game["board"]
    return GameResponse(
        game_id=game_id,
        white_player=game["white_player"],
        black_player=game["black_player"],
        white_type=game.get("white_type", PlayerType.HUMAN),
        black_type=game.get("black_type", PlayerType.HUMAN),
        moves=game["moves"],
        current_fen=board.fen(),
        current_turn="white" if board.turn else "black",
        is_game_over=board.is_game_over(),
        result=board.result() if board.is_game_over() else None,
        status="finished" if board.is_game_over() else "active"
    )

@app.get("/")
def read_root():
    return {"message": "Chess Game API", "version": "1.0"}

@app.post("/game/new", response_model=GameResponse)
async def create_game(game_data: GameCreate):
    """Create a new chess game"""
    game_id = str(uuid.uuid4())
    board = chess.Board()

    async with games_lock:
        games[game_id] = {
            "board": board,
            "white_player": game_data.white_player,
            "black_player": game_data.black_player,
            "white_type": game_data.white_type,
            "black_type": game_data.black_type,
            "moves": [],
            "move_reasoning": [],
            "created_at": datetime.now()
        }
        game_snapshot = dict(games[game_id])

    return _build_game_response(game_id, game_snapshot)

@app.get("/game/{game_id}", response_model=GameResponse)
async def get_game(game_id: str):
    """Get current game state"""
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")
        game_snapshot = dict(games[game_id])

    return _build_game_response(game_id, game_snapshot)

@app.post("/game/{game_id}/move", response_model=GameResponse)
async def make_move(game_id: str, move_request: MoveRequest):
    """Make a human move in the game"""
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")

        game = games[game_id]
        board = game["board"]

        if board.is_game_over():
            raise HTTPException(status_code=400, detail="Game is already over")

        # Validate it's a human's turn
        current_turn = board.turn
        player_type = game["white_type"] if current_turn else game["black_type"]
        if player_type != PlayerType.HUMAN:
            raise HTTPException(status_code=400, detail="It is the AI's turn")

        try:
            move = board.parse_san(move_request.move)
            board.push(move)
            game["moves"].append(move_request.move)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid move: {move_request.move}")

        game_snapshot = dict(game)

    return _build_game_response(game_id, game_snapshot)

@app.get("/game/{game_id}/legal-moves")
async def get_legal_moves(game_id: str):
    """Get all legal moves in current position"""
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")
        board = games[game_id]["board"]
        legal_moves = [board.san(move) for move in board.legal_moves]

    return {"game_id": game_id, "legal_moves": legal_moves, "count": len(legal_moves)}

@app.delete("/game/{game_id}")
async def delete_game(game_id: str):
    """Delete a game"""
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")
        del games[game_id]

    return {"message": "Game deleted successfully", "game_id": game_id}

@app.get("/games")
async def list_games():
    """List all active games"""
    async with games_lock:
        game_list = [
            {
                "game_id": game_id,
                "white_player": game_data["white_player"],
                "black_player": game_data["black_player"],
                "moves_count": len(game_data["moves"]),
                "is_game_over": game_data["board"].is_game_over(),
                "created_at": game_data["created_at"].isoformat()
            }
            for game_id, game_data in games.items()
        ]
    return {"games": game_list, "total": len(game_list)}

@app.post("/game/{game_id}/ai-move")
async def get_ai_move(game_id: str):
    """Get and execute the next move from the AI player whose turn it is"""
    # Read initial state under lock to avoid race on stale data
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")

        game = games[game_id]
        board = game["board"]

        if board.is_game_over():
            raise HTTPException(status_code=400, detail="Game is already over")

        current_turn = board.turn
        player_type = game["white_type"] if current_turn else game["black_type"]

        if player_type == PlayerType.HUMAN:
            raise HTTPException(status_code=400, detail="Current player is human, not AI")

        player_key = player_type.value
        if player_key not in ai_players:
            raise HTTPException(status_code=400, detail=f"Unknown AI player type: {player_type}")

        # Take a snapshot of the board state for the (slow) AI call
        board_snapshot = board.copy()
        moves_snapshot = list(game["moves"])

    ai_player = ai_players[player_key]
    logger.info("AI move requested: game=%s player=%s", game_id, ai_player.name)

    try:
        move_san, reasoning, thinking = await ai_player.get_move(board_snapshot, moves_snapshot)

        # Re-acquire lock to validate state is still consistent before applying the move
        async with games_lock:
            if game_id not in games:
                raise HTTPException(status_code=404, detail="Game no longer exists")

            game = games[game_id]
            board = game["board"]

            if board.is_game_over():
                raise HTTPException(status_code=400, detail="Game ended while waiting for AI move")

            # Verify it is still this AI's turn (no concurrent move was applied)
            recheck_turn = board.turn
            recheck_type = game["white_type"] if recheck_turn else game["black_type"]
            if recheck_type != player_type:
                raise HTTPException(status_code=409, detail="Turn changed while AI was thinking; please retry")

            move = board.parse_san(move_san)
            board.push(move)
            game["moves"].append(move_san)
            game["move_reasoning"].append({
                "move": move_san,
                "player": ai_player.name,
                "reasoning": reasoning,
                "thinking": thinking
            })
            game_snapshot = dict(game)

        return {
            "move": move_san,
            "reasoning": reasoning,
            "thinking": thinking,
            "game_state": _build_game_response(game_id, game_snapshot)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error("AI move failed: game=%s error=%s", game_id, str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="AI move generation failed. Please try again.")

@app.get("/game/{game_id}/move-history")
async def get_move_history(game_id: str):
    """Get full move history with AI reasoning"""
    async with games_lock:
        if game_id not in games:
            raise HTTPException(status_code=404, detail="Game not found")
        game = games[game_id]
        result = {
            "game_id": game_id,
            "moves": list(game["moves"]),
            "move_reasoning": list(game.get("move_reasoning", [])),
            "total_moves": len(game["moves"])
        }

    return result
