import random
import re
from abc import ABC, abstractmethod
from typing import Tuple, List, Optional
import chess


class AIPlayer(ABC):
    """Base class for AI chess players"""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    async def get_move(self, board: chess.Board, game_history: List[str]) -> Tuple[str, str, Optional[str]]:
        """
        Get the next move from the AI player.

        Args:
            board: Current chess board state
            game_history: List of moves in SAN notation

        Returns:
            Tuple of (move_san, reasoning, thinking)
            - move_san: The move in Standard Algebraic Notation (e.g., "e4", "Nf3")
            - reasoning: Explanation of why this move was chosen
            - thinking: Extended thinking/chain-of-thought content (None if not supported)
        """
        pass

    def _get_legal_moves(self, board: chess.Board) -> List[str]:
        """Get all legal moves in SAN notation"""
        return [board.san(move) for move in board.legal_moves]

    def _format_game_context(self, board: chess.Board, game_history: List[str], legal_moves: Optional[List[str]] = None) -> str:
        """Format the current game state for AI consumption"""
        context = f"Current Position (FEN): {board.fen()}\n\n"
        context += f"Turn: {'White' if board.turn else 'Black'}\n\n"

        if game_history:
            context += "Move History:\n"
            for i, move in enumerate(game_history, 1):
                if i % 2 == 1:
                    context += f"{(i+1)//2}. {move}"
                else:
                    context += f" {move}\n"
            if len(game_history) % 2 == 1:
                context += "\n"
        else:
            context += "Move History: (Game start)\n"

        moves_for_context = legal_moves if legal_moves is not None else self._get_legal_moves(board)
        context += f"\nLegal Moves: {', '.join(moves_for_context)}\n"

        # Add game status information
        if board.is_check():
            context += "\nStatus: CHECK\n"
        if board.is_checkmate():
            context += "\nStatus: CHECKMATE\n"
        if board.is_stalemate():
            context += "\nStatus: STALEMATE\n"

        return context

    def _build_prompt(self, board: chess.Board, game_context: str) -> str:
        """Build the standard chess prompt for AI consumption"""
        return f"""You are playing chess as {'White' if board.turn else 'Black'}.
Analyze the current position and choose your next move.

{game_context}

IMPORTANT: You must respond with EXACTLY this format:
MOVE: [your move in standard algebraic notation]
REASONING: [your strategic analysis and explanation]

Your move MUST be one of the legal moves listed above. Use standard algebraic notation (e.g., e4, Nf3, O-O, Qxe5).

Consider:
1. Tactical opportunities (checks, captures, threats)
2. Positional advantages (control of center, piece development, king safety)
3. Strategic plans (pawn structure, piece coordination)
4. Opponent's threats and your defensive needs

Choose the strongest move and explain your reasoning."""

    def _parse_response(self, response: str, legal_moves: List[str]) -> Tuple[str, str]:
        """Parse an AI response to extract move and reasoning"""
        lines = response.strip().split('\n')
        move = None
        reasoning = ""

        for line in lines:
            if line.startswith("MOVE:"):
                move_candidate = line.replace("MOVE:", "").strip()
                # Validate the move
                if move_candidate in legal_moves:
                    move = move_candidate
            elif line.startswith("REASONING:"):
                reasoning = line.replace("REASONING:", "").strip()
            elif reasoning and not line.startswith("MOVE:"):
                # Continue reasoning from previous lines
                reasoning += " " + line.strip()

        # If move not found or invalid, try to extract any legal move from the response
        if not move:
            for legal_move in legal_moves:
                if re.search(r'\b' + re.escape(legal_move) + r'\b', response):
                    move = legal_move
                    break

        # Last resort: pick a random legal move
        if not move:
            move = random.choice(legal_moves)
            reasoning = f"[FALLBACK] Could not parse move from response. Chose random move. Original response: {response[:100]}"

        if not reasoning:
            reasoning = "Strategic move based on position evaluation."

        return move, reasoning
