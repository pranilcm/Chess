from .ollama_base_player import OllamaBasePlayer


class Gemma3Player(OllamaBasePlayer):
    """AI player using Gemma 3 1B model via Ollama"""

    def __init__(
        self,
        name: str = "Gemma3",
        model: str = "gemma3:1b",
        think_enabled: bool = False
    ):
        super().__init__(name, model, think_enabled=think_enabled)
