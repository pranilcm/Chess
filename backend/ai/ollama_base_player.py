import logging
import random
import re
from typing import Tuple, List, Optional
import os
import chess
import httpx
from .base_player import AIPlayer

logger = logging.getLogger(__name__)


class OllamaBasePlayer(AIPlayer):
    """Base class for AI players using Ollama (local LLM runtime)"""

    def __init__(
        self,
        name: str,
        model: str,
        think_enabled: bool = True
    ):
        super().__init__(name)
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model
        self.think_enabled = think_enabled

    async def get_move(self, board: chess.Board, game_history: List[str]) -> Tuple[str, str, Optional[str]]:
        """Get move from Ollama"""
        legal_moves = self._get_legal_moves(board)
        game_context = self._format_game_context(board, game_history, legal_moves)
        prompt = self._build_prompt(board, game_context)

        try:
            async with httpx.AsyncClient(timeout=180.0) as client:
                data = await self._request_move_data(client, prompt)

            response_text = ""
            if isinstance(data, dict):
                message = data.get("message", {}) or {}
                response_text = message.get("content") or data.get("response") or ""

            # Extract thinking from Ollama native response or <think> tags
            thinking_text = None
            clean_response = response_text
            if isinstance(data, dict):
                thinking_text = data.get("thinking") or message.get("thinking")
            if response_text:
                tag_thinking, clean_response = self._extract_thinking(response_text)
                if thinking_text is None:
                    thinking_text = tag_thinking

            move, reasoning = self._parse_response(clean_response, legal_moves)
            return move, reasoning, thinking_text

        except Exception as e:
            logger.warning("Error communicating with Ollama API: %s", str(e), exc_info=True)
            # Fallback to a random legal move if API fails
            move = random.choice(legal_moves)
            reasoning = f"[FALLBACK] Error communicating with Ollama API. Chose random legal move."
            return move, reasoning, None

    async def _request_move_data(self, client: httpx.AsyncClient, prompt: str) -> dict:
        payload = self._build_payload(prompt, include_think=self.think_enabled)

        try:
            response = await client.post(f"{self.base_url}/api/chat", json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise self._format_http_error(exc) from exc

    def _build_payload(self, prompt: str, include_think: bool) -> dict:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": "You are a skilled chess player. Always respond in the exact format requested."},
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "options": {
                "temperature": 0.7
            }
        }

        if include_think:
            payload["think"] = True

        return payload

    def _format_http_error(self, exc: httpx.HTTPStatusError) -> RuntimeError:
        detail = ""
        try:
            detail = exc.response.text.strip()
        except Exception:
            detail = ""

        if detail:
            return RuntimeError(f"{exc}. Ollama response: {detail}")
        return RuntimeError(str(exc))

    def _extract_thinking(self, response: str) -> Tuple[Optional[str], str]:
        """Extract <think> tags from response (used by reasoning models like DeepSeek-R1).
        Returns (thinking_content, cleaned_response)."""
        think_match = re.search(r'<think>(.*?)</think>', response, re.DOTALL)
        if think_match:
            thinking = think_match.group(1).strip()
            clean = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL).strip()
            return thinking, clean
        return None, response
