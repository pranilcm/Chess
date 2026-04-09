from .ollama_base_player import OllamaBasePlayer


class DeepSeekPlayer(OllamaBasePlayer):
    """AI player using DeepSeek-R1 model via Ollama"""

    def __init__(
        self,
        name: str = "DeepSeek-R1",
        model: str = "deepseek-r1:1.5b",
        think_enabled: bool = True
    ):
        super().__init__(name, model, think_enabled=think_enabled)
