# Pose Corrector

Posture corrector using VLM API and laptop camera with macOS notifications.

## Setup

1. Install dependencies:
```bash
uv add opencv-python requests python-dotenv
```

2. Create `.env` file from example:
```bash
cp .env.example .env
```

3. Add your OpenRouter API key to `.env`:
```
OPENROUTER_API_KEY=your_actual_api_key_here
```

## Usage

### Basic usage (runs indefinitely):
```bash
uv run python main.py
```

### Specify model and duration:
```bash
uv run python main.py --model nvidia/nemotron-nano-12b-v2-vl:free --duration 30
```

### Debug mode (show captured images):
```bash
uv run python main.py --debug
```

### Available options:
- `--model`: OpenRouter model to use (default: nvidia/nemotron-nano-12b-v2-vl:free)
- `--duration`: Session duration in minutes (optional)
- `--interval`: Capture interval in seconds (default: 5)
- `--debug`: Show captured images for debugging

## Camera Permissions

On macOS, you'll need to grant camera permissions when prompted on first run.

## How It Works

1. Captures photos every 60 seconds
2. Sends images to OpenRouter API for posture analysis
3. If bad posture detected, shows macOS popup notification
4. Good posture is silently acknowledged
5. Press Ctrl+C to stop

## Session Statistics

The app tracks good vs bad posture count and displays summary when stopped.