from typing import Tuple, List, Optional
import os
import re
import chess
import httpx
from .base_player import AIPlayer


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
            # Fallback to a random legal move if API fails
            import random
            move = random.choice(legal_moves)
            reasoning = f"Error communicating with Ollama API: {str(e)}. Chose random legal move."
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

    def _parse_response(self, response: str, legal_moves: List[str]) -> Tuple[str, str]:
        """Parse Ollama's response to extract move and reasoning"""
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
