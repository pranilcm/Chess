# AI Chess Setup Guide

This guide will help you set up the Claude vs GPT-4 chess game.

## Prerequisites

- Python 3.8 or higher
- Node.js (for running a simple HTTP server for the frontend)
- API keys from Anthropic and OpenAI

## Step 1: Get API Keys

### Anthropic API Key (for Claude)
1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key

### OpenAI API Key (for GPT-4)
1. Go to https://platform.openai.com/api-keys
2. Sign up or log in
3. Create a new API key
4. Copy the key

## Step 2: Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Configure your API keys:
   - Open the `.env` file in the backend directory
   - Add your API keys:
```
ANTHROPIC_API_KEY=your_anthropic_key_here
OPENAI_API_KEY=your_openai_key_here
```

4. Start the backend server:
```bash
uvicorn main:app --reload
```

The backend will be running at `http://localhost:8000`

You can verify it's working by visiting `http://localhost:8000/docs` to see the API documentation.

## Step 3: Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Start a simple HTTP server:

**Using Python:**
```bash
python -m http.server 8080
```

**Or using Node.js:**
```bash
npx http-server -p 8080
```

3. Open your browser and go to:
```
http://localhost:8080
```

## Step 4: Create an AI vs AI Game

1. In the web interface, you'll see the game creation form with:
   - White Player name (default: "Claude")
   - White Player Type dropdown (select "Claude AI")
   - Black Player name (default: "GPT-4")
   - Black Player Type dropdown (select "GPT-4 AI")
   - Move Delay slider (default: 2 seconds)

2. Click "Create Game"

3. Click "Start Auto-Play" to watch Claude and GPT-4 battle it out!

## Features

### AI Reasoning Display
Each move will show:
- Which AI player made the move
- The move in chess notation
- The AI's reasoning for choosing that move

### Auto-Play Controls
- **Start Auto-Play**: Automatically plays moves with the configured delay
- **Stop Auto-Play**: Pauses the automatic playback
- **Next AI Move**: Manually trigger the next AI move (one at a time)

### Move Delay
Configure how long to wait between moves (0.5 to 10 seconds)

## Troubleshooting

### Backend Issues

**Error: "ANTHROPIC_API_KEY environment variable not set"**
- Make sure you've created the `.env` file in the backend directory
- Check that your API key is correctly pasted without extra spaces

**Error: "Module not found"**
- Run `pip install -r requirements.txt` again
- Make sure you're in the backend directory

### Frontend Issues

**Can't connect to backend**
- Make sure the backend is running on port 8000
- Check that the API_URL in `frontend/app.js` is set to `http://localhost:8000`

**Buttons not appearing**
- Make sure you selected AI player types (not Human) when creating the game
- Check the browser console for JavaScript errors

### API Issues

**Slow responses**
- This is normal - AI models can take several seconds to analyze positions
- GPT-4 and Claude Sonnet 4.5 are powerful models that need time to think

**API rate limits**
- Both Anthropic and OpenAI have rate limits
- If you hit limits, wait a few minutes before trying again
- Consider increasing the move delay to reduce API calls per minute

## Cost Considerations

Both Claude and GPT-4 APIs are paid services:
- Claude Sonnet 4.5: ~$3 per million input tokens, ~$15 per million output tokens
- GPT-4: ~$5 per million input tokens, ~$15 per million output tokens

A typical chess game of 50 moves will use approximately:
- Input tokens: ~50,000 tokens (position descriptions and prompts)
- Output tokens: ~5,000 tokens (move decisions and reasoning)

Estimated cost per game: $0.30 - $0.50

## Architecture

### Backend (`/backend`)
- `main.py` - FastAPI application with chess game logic
- `ai/base_player.py` - Base class for AI players
- `ai/claude_player.py` - Claude AI implementation
- `ai/gpt4_player.py` - GPT-4 AI implementation

### Frontend (`/frontend`)
- `index.html` - Main UI structure
- `app.js` - Game logic and API communication
- `style.css` - Styling and layout

### API Endpoints
- `POST /game/new` - Create a new game
- `GET /game/{game_id}` - Get game state
- `POST /game/{game_id}/move` - Make a manual move
- `POST /game/{game_id}/ai-move` - Get AI move
- `GET /game/{game_id}/move-history` - Get move history with reasoning
- `GET /game/{game_id}/legal-moves` - Get legal moves

## Next Steps

- Experiment with different AI models (adjust the model parameter in the AI player classes)
- Try different prompting strategies to see how it affects play style
- Add more AI players (e.g., different Claude models with different strategies)
- Implement game analysis features
- Add move annotations and evaluations

Enjoy watching the AIs battle it out!
