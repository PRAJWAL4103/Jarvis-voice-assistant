# Local Voice Assistant (Jarvis & Ultron)

A local, privacy-focused Windows voice assistant powered by **Ollama** (`qwen3.5:9b`), **faster-whisper** speech-to-text, and offline **Windows SAPI** text-to-speech.

It includes two ready-to-use personas:
- **Jarvis** (`jarvis.py`) — helpful PC assistant with the standard Windows voice.
- **Ultron** (`ultron.py`) — dry, calm persona with a red console theme and a processed metallic voice effect.

## Features

- **Local wake-word & speech recognition** — runs `faster-whisper` (`small`, CPU `int8`) completely offline.
- **Local LLM tool calling** — uses Ollama with `qwen3.5:9b` (`think=False`) and recent conversation memory (last 8 messages).
- **Allowlisted app launcher** — opens only explicitly allowed apps (Notepad, Calculator, Paint, File Explorer, Chrome, Edge, Brave, Settings, VS Code, Aeri, Antigravity IDE, and Steam).
- **Website launcher & browser choice** — opens YouTube, Google, GitHub, Gmail, LeetCode, or Twitch in your default browser or a specified browser.
- **Music controls** — direct play/pause/resume/stop media-key shortcuts that bypass the LLM for instant response, plus opening Aeri to play music.
- **Web search & spoken answers** — opens Google search results in the browser, or looks up facts via DuckDuckGo (`ddgs`) and answers aloud in two short sentences.
- **Offline text-to-speech** — uses built-in Windows `System.Speech` (no cloud TTS or API keys required).

## Quick Start

For full step-by-step instructions (including portable mode and troubleshooting), see **[INSTALL.md](INSTALL.md)**.

```powershell
# 1. Install Ollama from https://ollama.com and pull the model
ollama pull qwen3.5:9b

# 2. Clone the repository and create a virtual environment
git clone https://github.com/PRAJWAL4103/Jarvis-voice-assistant.git
cd Jarvis-voice-assistant
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# 3. Run Jarvis or Ultron
python jarvis.py
# or:
python ultron.py
```

You can also double-click `start_jarvis.bat` or `start_ultron.bat` to start Ollama automatically (if not already running) and launch the assistant.

## Requirements

- **OS:** Windows 10 or Windows 11 (uses `os.startfile`, `keybd_event`, and `System.Speech`)
- **Python:** 3.10+ (tested on Python 3.12.10)
- **Ollama:** installed and running locally
- **Hardware:** microphone, speakers/headphones, and enough RAM/VRAM for `qwen3.5:9b` (~6.2 GB on disk; Whisper `small` downloads ~460 MB on first run)

## Usage & Example Commands

When launched, stay quiet for **2 seconds** while the assistant calibrates its background noise threshold. Once it announces it is ready, speak the wake word followed by your command (or say just the wake word and wait for *"Yes?"*):

| Say... | What it does |
| --- | --- |
| *"Jarvis, open notepad"* | Opens Notepad |
| *"Jarvis, open Antigravity"* | Opens Antigravity IDE (also handles *"anti gravity"*) |
| *"Jarvis, open Steam"* | Opens Steam |
| *"Jarvis, open YouTube in Brave"* | Opens YouTube in Brave browser |
| *"Jarvis, play music"* | Opens Aeri, waits 6 s, and presses Play/Pause |
| *"Jarvis, pause"* / *"resume"* / *"stop"* | Presses the keyboard media Play/Pause key directly |
| *"Jarvis, search for Rust tutorials"* | Opens Google search results in your browser |
| *"Jarvis, what's the weather in Tokyo?"* | Searches DuckDuckGo and answers aloud |
| *"Jarvis, goodbye"* / *"exit"* | Shuts down the assistant |

For Ultron, use the wake word **"Ultron"** (also matches *"altron"*, *"ultran"*, or *"ultra on"*).

## Supported Apps & Websites

| Category | Entries |
| --- | --- |
| **Apps** | `notepad`, `calculator`, `paint`, `file explorer`, `chrome`, `edge`, `brave`, `settings`, `vscode`, `aeri`, `antigravity`, `steam` |
| **Websites** | `youtube`, `google`, `github`, `gmail`, `leetcode`, `twitch` |

## Configuration

All settings live at the top of `jarvis.py` and `ultron.py`:

- **LLM model:** change `MODEL = "qwen3.5:9b"` to any tool-capable Ollama model you have pulled.
- **Wake word:** edit the `WAKE` regex pattern.
- **Apps & websites:** add or remove entries in `APPS` and `SITES` (and update the `open_app` / `open_website` docstrings so the model knows about them).
- **Whisper model size:** change `WhisperModel("small", ...)` to `"tiny"`, `"base"`, or `"medium"` depending on your CPU speed and accuracy needs.
- **Microphone:** by default, `sounddevice` uses your Windows default input device. Switching to a wired/USB mic only requires setting it as default in Windows Sound Settings and restarting the script.

## Project Structure

```text
.
├── jarvis.py          # Jarvis voice assistant
├── ultron.py          # Ultron voice assistant (metallic voice + red theme)
├── start_jarvis.bat   # Portable Windows launcher for Jarvis
├── start_ultron.bat   # Portable Windows launcher for Ultron
├── requirements.txt   # Direct Python dependencies
├── README.md          # Project overview and usage
├── INSTALL.md         # Step-by-step setup and troubleshooting
├── SECURITY.md        # Security design and pre-push safety checklist
├── LICENSE            # MIT License
├── .gitignore         # Excludes app/, models/, cache/, venv/, secrets, etc.
└── .gitattributes     # Consistent line endings (LF for code/docs, CRLF for .bat)
```

Local runtime directories (`app/`, `models/`, `cache/`, `venv/`, `__pycache__/`) are intentionally excluded via `.gitignore` because they total over 10 GB and are specific to your machine.

## Security & Safety

- **No API keys or secrets** are needed or stored in this repository.
- **App allowlist:** the LLM can only launch applications explicitly registered in `APPS`.
- **Prompt-injection isolation:** `look_up()` calls Ollama **without** tools when summarizing web results, so untrusted web text cannot trigger actions.
- **Safe TTS execution:** spoken text is passed to PowerShell via environment variables (`JARVIS_SAY` / `VOICE_TEXT`) rather than string interpolation.
- **Local audio processing:** microphone audio is never sent to any cloud service.

See **[SECURITY.md](SECURITY.md)** for full details and a pre-push checklist.

## License

This project is released under the [MIT License](LICENSE).
