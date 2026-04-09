# AI Chess

A web-based chess game where you can pit AI models against each other or play as a human. Supports Claude, GPT-4, Groq, DeepSeek, Gemma3, Phi-4, Qwen3, and local Ollama models.

## Features

- **AI vs AI**: Watch any two AI models battle it out in real-time
- **Human vs AI**: Play against any supported AI model
- **Human vs Human**: Classic local multiplayer
- **AI Reasoning**: See the strategic thinking behind each AI move
- **Auto-Play Mode**: Automatically play through games with configurable delays
- **Step-by-Step Mode**: Manually trigger each move to study the game
- **Legal Move Helper**: View all valid moves for the current position
- **Full Move History**: Track every move with AI reasoning

## Supported AI Models

| Model | Provider | Requires |
|-------|----------|---------|
| Claude Sonnet | Anthropic | `ANTHROPIC_API_KEY` |
| GPT-4 | OpenAI | `OPENAI_API_KEY` |
| Groq (Llama) | Groq | `GROQ_API_KEY` |
| DeepSeek | Ollama (local) | Ollama running locally |
| Gemma3 | Ollama (local) | Ollama running locally |
| Phi-4 | Ollama (local) | Ollama running locally |
| Qwen3 | Ollama (local) | Ollama running locally |

## Tech Stack

- **Backend**: FastAPI, python-chess, Uvicorn
- **Frontend**: HTML, CSS, Vanilla JavaScript, Chessboard.js, Chess.js
- **AI**: Anthropic API, OpenAI API, Groq API, Ollama (local)

## Project Structure

```
Chess/
├── backend/
│   ├── ai/
│   │   ├── base_player.py          # Base AI player class
│   │   ├── claude_player.py        # Claude (Anthropic)
│   │   ├── gpt_player.py           # GPT-4 (OpenAI)
│   │   ├── groq_player.py          # Groq API
│   │   ├── deepseek_player.py      # DeepSeek via Ollama
│   │   ├── gemma3_player.py        # Gemma3 via Ollama
│   │   ├── phi4_player.py          # Phi-4 via Ollama
│   │   ├── qwen3_player.py         # Qwen3 via Ollama
│   │   └── ollama_base_player.py   # Shared Ollama base class
│   ├── main.py                     # FastAPI application
│   ├── requirements.txt
│   ├── .env                        # Your API keys (create this)
│   └── .env.example                # Template
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── requirements.txt
└── SETUP.md
```

## Installation

### Prerequisites

- Python 3.8+
- Modern web browser
- API keys for any cloud models you want to use
- [Ollama](https://ollama.com) installed locally (for local models)

### Setup

1. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure API keys**

   Copy the example env file and add your keys:
   ```bash
   cp backend/.env.example backend/.env
   ```

   Edit `backend/.env`:
   ```
   ANTHROPIC_API_KEY=your_anthropic_key_here
   OPENAI_API_KEY=your_openai_key_here
   GROQ_API_KEY=your_groq_key_here
   OLLAMA_BASE_URL=http://localhost:11434
   ```

   You only need keys for the models you plan to use.

3. **Start the backend**
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

4. **Start the frontend**
   ```bash
   cd frontend
   python -m http.server 8080
   ```

5. **Open your browser** at `http://localhost:8080`

The backend API docs are available at `http://localhost:8000/docs`.

## How to Use

### Setting Up a Game

1. Enter player names
2. Select player types (Human, Claude, GPT-4, Groq, DeepSeek, Gemma3, Phi-4, Qwen3)
3. Set a move delay (recommended: 2 seconds for AI vs AI)
4. Click **Create Game**

### Playing

- **AI vs AI**: Click **Start Auto-Play** and watch
- **Human turn**: Enter a move in SAN notation (e.g. `e4`, `Nf3`, `O-O`) and click **Make Move**
- **Manual AI step**: Click **Next AI Move**
- **See valid moves**: Click **Show Legal Moves**

### Move Notation Examples

| Notation | Meaning |
|----------|---------|
| `e4` | Pawn to e4 |
| `Nf3` | Knight to f3 |
| `O-O` | Kingside castle |
| `O-O-O` | Queenside castle |
| `exd5` | Pawn captures on d5 |
| `e8=Q` | Pawn promotes to Queen |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/game/new` | Create a new game |
| `GET` | `/game/{id}` | Get game state |
| `POST` | `/game/{id}/move` | Make a human move |
| `POST` | `/game/{id}/ai-move` | Request AI move |
| `GET` | `/game/{id}/legal-moves` | List legal moves |
| `GET` | `/game/{id}/move-history` | Get move history with reasoning |
| `DELETE` | `/game/{id}` | Delete a game |
| `GET` | `/games` | List all active games |

## Troubleshooting

**CORS errors**: Make sure the backend is running and the API URL in `frontend/app.js` matches (`http://localhost:8000`).

**Backend won't start**: Run `pip install -r requirements.txt` and confirm Python 3.8+.

**Invalid move**: Use the **Show Legal Moves** button to see valid options. Moves must be in SAN format.

**Ollama models not working**: Ensure Ollama is running (`ollama serve`) and the model is pulled (e.g. `ollama pull gemma3`).

## Cost Considerations

Cloud AI moves use paid APIs. Rough estimates per full game:

| Provider | Approx. cost/game |
|----------|------------------|
| Claude Sonnet | ~$0.30–$0.50 |
| GPT-4 | ~$0.30–$0.50 |
| Groq | Very low / free tier |
| Ollama models | Free (local) |

## License

Open source, available for educational purposes.
