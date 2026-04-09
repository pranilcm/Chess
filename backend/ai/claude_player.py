from typing import Tuple, List, Optional
import chess
import logging
import os
import re
from anthropic import AsyncAnthropic
from .base_player import AIPlayer

logger = logging.getLogger(__name__)


class ClaudePlayer(AIPlayer):
    """AI player using Claude (Anthropic) with extended thinking enabled"""

    def __init__(self, name: str = "Claude", model: str = "claude-sonnet-4-6"):
        super().__init__(name)
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model

    async def get_move(self, board: chess.Board, game_history: List[str]) -> Tuple[str, str, Optional[str]]:
        """Get move from Claude with extended thinking enabled"""
        legal_moves = self._get_legal_moves(board)
        game_context = self._format_game_context(board, game_history, legal_moves)

        prompt = f"""You are playing chess as {'White' if board.turn else 'Black'}.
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

        try:
            message = await self.client.messages.create(
                model=self.model,
                max_tokens=16000,
                thinking={
                    "type": "enabled",
                    "budget_tokens": 10000
                },
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            # Extract thinking and text content from response
            thinking_text = None
            response_text = None

            for block in message.content:
                if block.type == "thinking":
                    thinking_text = block.thinking
                elif block.type == "text":
                    response_text = block.text

            if not response_text:
                raise ValueError("No text content in Claude response")

            move, reasoning = self._parse_response(response_text, legal_moves)
            return move, reasoning, thinking_text

        except Exception as e:
            logger.error("Error communicating with Claude API: %s", str(e))
            # Fallback to a random legal move if API fails
            import random
            move = random.choice(legal_moves)
            reasoning = f"Error communicating with Claude API: {str(e)}. Chose random legal move."
            return move, reasoning, None

    def _parse_response(self, response: str, legal_moves: List[str]) -> Tuple[str, str]:
        """Parse Claude's response to extract move and reasoning"""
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

        # Last resort: pick first legal move
        if not move:
            import random
            move = random.choice(legal_moves)
            reasoning = f"Could not parse move from response. Chose random move. Original response: {response[:100]}"

        if not reasoning:
            reasoning = "Strategic move based on position evaluation."

        return move, reasoning
