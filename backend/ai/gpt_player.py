import random
from typing import Tuple, List, Optional
import chess
import logging
import os
from openai import AsyncOpenAI
from .base_player import AIPlayer

logger = logging.getLogger(__name__)


class GPTPlayer(AIPlayer):
    """AI player using OpenAI GPT models"""

    def __init__(self, name: str = "GPT", model: str = "gpt-4o"):
        super().__init__(name)
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

    async def get_move(self, board: chess.Board, game_history: List[str]) -> Tuple[str, str, Optional[str]]:
        """Get move from GPT"""
        legal_moves = self._get_legal_moves(board)
        game_context = self._format_game_context(board, game_history, legal_moves)
        prompt = self._build_prompt(board, game_context)

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1024,
            )

            response_text = response.choices[0].message.content
            if not response_text:
                raise ValueError("No content in GPT response")

            move, reasoning = self._parse_response(response_text, legal_moves)
            return move, reasoning, None

        except Exception as e:
            logger.warning("Error communicating with OpenAI API: %s", str(e), exc_info=True)
            move = random.choice(legal_moves)
            reasoning = f"[FALLBACK] Error communicating with OpenAI API. Chose random legal move."
            return move, reasoning, None
