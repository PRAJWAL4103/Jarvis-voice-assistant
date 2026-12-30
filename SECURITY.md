# Security & Git Safety

## Built-in Safety Measures

1. **No hardcoded secrets or personal paths**
   - No API keys, tokens, or credentials are used.
   - App lookup uses environment variables (`LOCALAPPDATA`, `APPDATA`, `PROGRAMDATA`, `PROGRAMFILES(X86)`) rather than hardcoded usernames.
2. **Allowlisted app execution**
   - `open_app()` only opens apps explicitly listed in `APPS`. Requests outside that allowlist are refused.
3. **Prompt-injection isolation for web lookups**
   - `look_up()` calls Ollama **without** `tools` when summarizing DuckDuckGo results, preventing text on web pages from invoking tool calls.
4. **Safe PowerShell TTS invocation**
   - Spoken text and file paths are passed via environment variables (`JARVIS_SAY`, `VOICE_TEXT`, `VOICE_FILE`) instead of string interpolation, preventing command injection.
5. **Local audio & inference**
   - Microphone recording, Whisper transcription, and LLM inference stay on your local machine.
   - Only `search_web` and `look_up` access the internet.

## Pre-Push Checklist

Before pushing to GitHub, verify:

- [x] `.gitignore` is committed so `app/`, `models/`, `cache/`, `venv/`, and `__pycache__/` are never staged (they exceed 10 GB and would fail GitHub's 100 MB per-file limit).
- [ ] Run `git status` and confirm only source/docs/launcher files are staged:
  - `jarvis.py`, `ultron.py`
  - `start_jarvis.bat`, `start_ultron.bat`
  - `requirements.txt`, `README.md`, `INSTALL.md`, `SECURITY.md`, `LICENSE`
  - `.gitignore`, `.gitattributes`
- [ ] No `.env`, logs, `.wav` files, or personal config files are staged.
- [x] Repository URL and license owner are set for `PRAJWAL4103/Jarvis-voice-assistant`.

## Reporting Issues

If you discover a security concern, please open an issue without posting personal data, API keys, or local logs.
