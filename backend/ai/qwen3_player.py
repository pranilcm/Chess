from .ollama_base_player import OllamaBasePlayer


class Qwen3Player(OllamaBasePlayer):
    """AI player using Qwen3 model via Ollama"""

    def __init__(
        self,
        name: str = "Qwen3",
        model: str = "qwen3:1.7b",
        think_enabled: bool = True
    ):
        super().__init__(name, model, think_enabled=think_enabled)
