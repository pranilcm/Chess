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
