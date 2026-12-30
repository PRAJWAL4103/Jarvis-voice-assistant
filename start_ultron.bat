@echo off
cd /d "%~dp0"
if exist "models" set "OLLAMA_MODELS=%~dp0models"
if exist "cache" set "HF_HOME=%~dp0cache\huggingface"
if exist "cache" set "PIP_CACHE_DIR=%~dp0cache\pip"
tasklist | find /i "ollama.exe" >nul || (
    if exist "app\ollama.exe" (
        start "Ollama" /min "app\ollama.exe" serve
    ) else (
        start "Ollama" /min ollama serve
    )
)
timeout /t 5 >nul
if exist "venv\Scripts\python.exe" (
    "venv\Scripts\python.exe" ultron.py
) else (
    python ultron.py
)
pause
