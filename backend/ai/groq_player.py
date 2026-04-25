import random
from typing import Tuple, List, Optional
import chess
import logging
import os
from openai import AsyncOpenAI
from .base_player import AIPlayer

logger = logging.getLogger(__name__)


class GroqPlayer(AIPlayer):
    """AI player using Groq (free tier) via OpenAI-compatible API"""

    def __init__(self, name: str = "Groq", model: str = "llama-3.3-70b-versatile", thinking: bool = True, reasoning_effort: str = "high", max_tokens: int = 8192):
        super().__init__(name)
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )
        self.model = model
        self.thinking = thinking
        self.reasoning_effort = reasoning_effort
        self.max_tokens = max_tokens

    async def get_move(self, board: chess.Board, game_history: List[str]) -> Tuple[str, str, Optional[str]]:
        """Get move from Groq"""
        legal_moves = self._get_legal_moves(board)
        game_context = self._format_game_context(board, game_history, legal_moves)
        prompt = self._build_prompt(board, game_context)

        try:
            kwargs = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": self.max_tokens,
            }
            if self.thinking:
                kwargs["reasoning_effort"] = self.reasoning_effort

            response = await self.client.chat.completions.create(**kwargs)

            message = response.choices[0].message
            logger.info("Groq raw response — content: %r | reasoning_content: %r", message.content, getattr(message, "reasoning_content", None))
            response_text = message.content
            thinking_text = getattr(message, "reasoning_content", None)

            # Some thinking models return content only in reasoning_content
            if not response_text and thinking_text:
                response_text = thinking_text
                thinking_text = None
            elif not response_text:
                raise ValueError("No content in Groq response")
            move, reasoning = self._parse_response(response_text, legal_moves)
            return move, reasoning, thinking_text

        except Exception as e:
            logger.warning("Error communicating with Groq API: %s", str(e), exc_info=True)
            move = random.choice(legal_moves)
            reasoning = f"[FALLBACK] Error communicating with Groq API. Chose random legal move."
            return move, reasoning, None
