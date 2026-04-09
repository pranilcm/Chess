# AI Chess: Claude vs GPT-4

Watch Claude Sonnet 4.5 and GPT-4 battle it out in real-time chess matches! A web-based chess game visualizer that supports human players, AI players, and AI vs AI matches. The application uses a FastAPI backend for chess logic and AI integration, with a modern JavaScript frontend for visualization.

## Features

### Core Features
- Create chess games with custom player names and types (Human, Claude AI, GPT-4 AI)
- Real-time chess board visualization with animated updates
- Make moves using standard algebraic notation (SAN)
- View all legal moves for the current position
- Track complete game history with AI reasoning
- Automatic game state management (check, checkmate, stalemate)
- RESTful API for game management

### AI Features (NEW!)
- **AI vs AI Matches**: Watch Claude and GPT-4 play against each other
- **AI Reasoning Display**: See the strategic thinking behind each AI move
- **Auto-Play Mode**: Automatically play through entire games with configurable delays
- **Step-by-Step Mode**: Manually trigger each AI move to study the game
- **Configurable Speed**: Set move delays from 0.5 to 10 seconds
- **Mixed Mode**: Play as a human against an AI opponent

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **python-chess** - Chess logic and move validation
- **Anthropic API** - Claude AI integration
- **OpenAI API** - GPT-4 AI integration
- **Uvicorn** - ASGI server

### Frontend
- **HTML/CSS/JavaScript** - Core web technologies
- **Chessboard.js** - Chess board visualization
- **Chess.js** - Client-side chess validation
- **Fetch API** - AJAX communication with backend

## Project Structure

```
Ai_Chess/
├── backend/
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── base_player.py      # Base AI player class
│   │   ├── claude_player.py    # Claude AI implementation
│   │   └── gpt4_player.py      # GPT-4 AI implementation
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env                    # API keys (you create this)
│   └── .env.example           # Template for .env
├── frontend/
│   ├── index.html             # Main HTML page
│   ├── style.css              # Styling
│   └── app.js                 # JavaScript logic and AJAX calls
├── README.md                  # This file
└── SETUP.md                   # Detailed setup guide
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)
- **API Keys** (for AI features):
  - Anthropic API key (for Claude) - Get from https://console.anthropic.com/
  - OpenAI API key (for GPT-4) - Get from https://platform.openai.com/api-keys

### Quick Setup

**For detailed instructions, see [SETUP.md](SETUP.md)**

1. **Install Python dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Configure API keys**

   Edit `backend/.env` and add your API keys:
   ```
   ANTHROPIC_API_KEY=your_anthropic_key_here
   OPENAI_API_KEY=your_openai_key_here
   ```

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

5. **Open your browser**

   Navigate to `http://localhost:8080`

## Running the Application

### Step 1: Start the Backend Server

1. Make sure you're in the project root directory
2. Run the FastAPI server:
   ```bash
   uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```

   The backend will start on `http://localhost:8000`

   You can view the automatic API documentation at:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Step 2: Open the Frontend

1. Open the `frontend/index.html` file in your web browser:
   - Option 1: Double-click the file
   - Option 2: Right-click and select "Open with" > Your browser
   - Option 3: Drag the file into your browser window
   - Option 4: Use a simple HTTP server (recommended for best compatibility):
     ```bash
     cd frontend
     python3 -m http.server 8080
     ```
     Then navigate to `http://localhost:8080`

## How to Use

### Creating an AI vs AI Game

1. Enter player names (e.g., "Claude" and "GPT-4")
2. Select **Player Types**:
   - White Player Type: "Claude AI"
   - Black Player Type: "GPT-4 AI"
3. Set **Move Delay** (recommended: 2 seconds)
4. Click **Create Game**
5. Click **Start Auto-Play** to watch them battle!

### Creating a Human vs AI Game

1. Enter your name for one player
2. Set your player type to "Human"
3. Set the opponent to "Claude AI" or "GPT-4 AI"
4. Click **Create Game**
5. Make your moves manually, click **Next AI Move** for the AI's turn

### Creating a Human vs Human Game

1. Enter both player names
2. Keep both player types as "Human"
3. Click **Create Game**
4. Enter moves manually using standard algebraic notation (SAN)

### AI Controls

- **Start Auto-Play**: Automatically play through the game with delays
- **Stop Auto-Play**: Pause automatic playback
- **Next AI Move**: Manually trigger the next AI move (step-by-step mode)

### AI Reasoning

Each AI move displays:
- Which player made the move
- The move in chess notation
- Strategic explanation for the move

### Making Manual Moves (Human Players)

1. Enter a move in standard algebraic notation (SAN) in the move input field
   - Examples: `e4`, `Nf3`, `O-O` (kingside castle), `O-O-O` (queenside castle), `Qxd5`
2. Click **Make Move** or press Enter

### Viewing Legal Moves

- Click **Show Legal Moves** to see all valid moves for the current position
- Click on any legal move to automatically enter it in the move input

### Game Information

The interface displays:
- Player names with types (White and Black)
- Current turn
- Game status (Active or Game Over with result)
- Complete move history
- AI reasoning for each move
- Game ID

### Starting a New Game

- Click **New Game** to reset and create another game

## API Endpoints

The backend provides the following REST API endpoints:

### Game Management

- `POST /game/new` - Create a new game
  - Body: `{"white_player": "string", "black_player": "string", "white_type": "human|claude|gpt4", "black_type": "human|claude|gpt4"}`
  - Returns: Game state with game_id

- `GET /game/{game_id}` - Get current game state
  - Returns: Complete game information including player types

- `POST /game/{game_id}/move` - Make a manual move (human players)
  - Body: `{"move": "e4"}`
  - Returns: Updated game state

- `POST /game/{game_id}/ai-move` - Request AI move (NEW!)
  - Returns: AI move with reasoning and updated game state

- `GET /game/{game_id}/legal-moves` - Get all legal moves
  - Returns: List of valid moves in current position

- `GET /game/{game_id}/move-history` - Get move history with AI reasoning (NEW!)
  - Returns: All moves with reasoning explanations

- `DELETE /game/{game_id}` - Delete a game

- `GET /games` - List all active games

## Move Notation Examples

Standard Algebraic Notation (SAN) examples:

- `e4` - Pawn to e4
- `Nf3` - Knight to f3
- `Bb5` - Bishop to b5
- `Qh5` - Queen to h5
- `O-O` - Kingside castling
- `O-O-O` - Queenside castling
- `exd5` - Pawn on e-file captures on d5
- `Nxe5` - Knight captures on e5
- `e8=Q` - Pawn promotion to Queen
- `Rad1` - Rook from a-file to d1 (disambiguating move)

## Troubleshooting

### CORS Errors

If you see CORS errors in the browser console:
- Make sure the backend is running
- Verify the API_URL in `frontend/app.js` matches your backend URL (default: `http://localhost:8000`)

### Backend Not Starting

- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check if port 8000 is already in use
- Verify Python version is 3.8+

### Moves Not Working

- Verify the move is in valid SAN format
- Check the console for error messages
- Use the "Show Legal Moves" button to see valid options

## Development

### Running in Development Mode

The FastAPI server runs with `--reload` flag by default, which automatically restarts when code changes are detected.

### Testing the API

You can test the API using:
- The automatic Swagger UI at `http://localhost:8000/docs`
- cURL commands
- Postman or similar API testing tools

Example cURL command:
```bash
curl -X POST "http://localhost:8000/game/new" \
  -H "Content-Type: application/json" \
  -d '{"white_player": "Magnus", "black_player": "Hikaru"}'
```

## Cost Considerations

AI chess matches use paid API services:
- **Claude Sonnet 4.5**: ~$3 per million input tokens, ~$15 per million output tokens
- **GPT-4**: ~$5 per million input tokens, ~$15 per million output tokens

Typical costs per game:
- **Tokens used**: ~50,000-60,000 tokens per full game
- **Estimated cost**: $0.30 - $0.50 per complete game
- **Game duration**: 5-15 minutes with 2 second move delays

## Future Enhancements

Possible features to add:
- Database persistence (PostgreSQL, MongoDB)
- User authentication
- Game replay functionality
- More AI models (Claude Opus, GPT-4 Turbo, etc.)
- Different AI playing styles/strategies
- Real-time multiplayer with WebSockets
- PGN import/export
- Move animations
- Time controls
- ELO rating system for AI models
- Stockfish integration for game analysis
- Tournament mode (multiple games)

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check:
- FastAPI documentation: https://fastapi.tiangolo.com/
- python-chess documentation: https://python-chess.readthedocs.io/
- Chessboard.js documentation: https://chessboardjs.com/
