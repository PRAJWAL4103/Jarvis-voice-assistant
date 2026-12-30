# Installation Guide

This guide walks through setting up **Jarvis** and **Ultron** on Windows 10/11.

## Prerequisites

- Windows 10 or 11
- [Python 3.10+](https://www.python.org/downloads/) (tested with Python 3.12.10) — check **"Add Python to PATH"** during installation
- Working microphone and speakers/headphones
- Internet access for initial setup (and optionally for `look_up` / `search_web` commands)
- ~7 GB free disk space (LLM model weights + Whisper `small` model)

---

## Option A: Standard Setup (Recommended)

### 1. Install Ollama and pull the model

Download and install Ollama from [https://ollama.com/download](https://ollama.com/download), then open PowerShell and run:

```powershell
ollama pull qwen3.5:9b
```

*(Optional)* If you want a smaller/faster model for lower-RAM PCs, pull a different tool-calling model and update `MODEL` in `jarvis.py` / `ultron.py`.

### 2. Clone the repository

```powershell
git clone https://github.com/PRAJWAL4103/Jarvis-voice-assistant.git
cd Jarvis-voice-assistant
```

### 3. Create a virtual environment and install dependencies

```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the assistant

Either double-click **`start_jarvis.bat`** / **`start_ultron.bat`**, or run from PowerShell:

```powershell
venv\Scripts\python.exe jarvis.py
```

On the first run, `faster-whisper` automatically downloads the `small` model (~460 MB) into your Hugging Face cache.

Stay quiet for **2 seconds** when you see `Stay quiet for 2 seconds...` so the assistant calibrates the microphone noise threshold.

---

## Option B: Portable Folder Layout

Both `start_jarvis.bat` and `start_ultron.bat` automatically detect and use a self-contained folder layout if you place these directories inside the repo root (all ignored by `.gitignore`):

```text
<repo-root>/
├── app/       # Portable Ollama binaries (app\ollama.exe)
├── models/    # Sets OLLAMA_MODELS=<repo-root>\models
├── cache/     # Sets HF_HOME and PIP_CACHE_DIR under <repo-root>\cache
└── venv/      # Python virtual environment
```

When `app\ollama.exe`, `models\`, or `cache\` are not present, the `.bat` launchers automatically fall back to your system-wide `ollama` installation and default cache directories.

---

## Verifying Your Microphone

Jarvis and Ultron use your Windows **default** recording device. To check which device `sounddevice` sees:

```powershell
venv\Scripts\python.exe -c "import sounddevice as sd; print('Default:', sd.default.device); print(sd.query_devices())"
```

If you plug in a wired or USB microphone:
1. Open **Windows Settings → System → Sound → Input** and select the microphone as default.
2. Restart Jarvis/Ultron so it attaches to the new default device and recalibrates the 2-second quiet threshold.

*(Optional)* To pin a specific device index instead of using the Windows default, pass `device=<index>` to both `sd.rec(...)` and `sd.InputStream(...)`.

---

## Troubleshooting

### `Sorry, that did not work.` or connection error to Ollama
- Make sure Ollama is running (`ollama serve` or launch via `start_jarvis.bat`).
- Confirm the model is downloaded: `ollama list` should include `qwen3.5:9b`.

### Assistant doesn't hear you or triggers on background noise
- Check that the right microphone is set as Windows default and isn't muted.
- Stay quiet during the 2-second calibration at startup.
- If your room is noisy or your mic is quiet, tune `threshold = max(..., 0.01)` in `main()`.

### `I could not find <app>.`
- `vscode` expects `code` to be on your `PATH`.
- `aeri` searches the Windows Start Menu for `aeri.lnk`.
- `antigravity` expects `%LOCALAPPDATA%\Programs\Antigravity IDE\Antigravity IDE.exe`.
- `steam` expects `C:\Program Files (x86)\Steam\steam.exe` (or `%PROGRAMFILES(X86)%\Steam\steam.exe`).
- Update the path in `open_app()` if you installed an app somewhere else.

### `pip install` fails on `faster-whisper` or `av`
- Make sure you're using 64-bit Python 3.10–3.12 on Windows.
- Upgrade pip first: `python -m pip install --upgrade pip`.

### No voice output (TTS)
- Both assistants rely on Windows `System.Speech` via PowerShell.
- Verify your default output device (speakers/headphones) is selected and not muted.
- For Ultron, make sure your temp folder (`%TEMP%`) is writable so `ultron.wav` can be created and played back.

### `git` is not recognized
- If you haven't installed Git yet, download it from [https://git-scm.com/download/win](https://git-scm.com/download/win) or use [GitHub Desktop](https://desktop.github.com/).
