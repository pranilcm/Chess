import random
from typing import Tuple, List, Optional
import chess
import logging
import os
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
        prompt = self._build_prompt(board, game_context)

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
            logger.warning("Error communicating with Claude API: %s", str(e), exc_info=True)
            # Fallback to a random legal move if API fails
            move = random.choice(legal_moves)
            reasoning = f"[FALLBACK] Error communicating with Claude API. Chose random legal move."
            return move, reasoning, None
