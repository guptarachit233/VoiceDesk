# VoiceDesk

A local, voice-controlled desktop assistant for Windows built using Python and Faster Whisper.

## Current Features

- Push-to-talk activation using Ctrl + Space
- Local speech-to-text recognition
- Automatic Google search
- No paid AI API required
- Runs locally on Windows

## Tech Stack

- Python
- Faster Whisper
- SoundDevice
- NumPy
- Keyboard
- WebBrowser

## Installation

1. Clone the repository.
2. Create a virtual environment.
3. Install the dependencies.

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## Usage

Hold Ctrl + Space, speak your query, and release the keys to search Google.

Press Ctrl + C in the terminal to stop the assistant.

The speech recognition model downloads on first use. Google searches require an internet connection.

## Roadmap

- [x] Voice-to-Google search
- [ ] Voice commands for websites
- [ ] Desktop application launching
- [ ] Local AI summarization
- [ ] Natural language command processing
- [ ] Desktop interface