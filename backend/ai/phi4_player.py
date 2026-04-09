from .ollama_base_player import OllamaBasePlayer


class Phi4Player(OllamaBasePlayer):
    """AI player using Phi-4 Mini Reasoning model via Ollama"""

    def __init__(
        self,
        name: str = "Phi4",
        model: str = "phi4-mini-reasoning:3.8b",
        think_enabled: bool = False
    ):
        super().__init__(name, model, think_enabled=think_enabled)
