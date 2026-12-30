"""Ultron: say "Ultron, open notepad" or "Ultron, search for Rust tutorials"."""
import ctypes
import glob
import os
import queue
import re
import shutil
import subprocess
import time
import tempfile
import urllib.parse
import wave
import webbrowser

import numpy as np
import ollama
import sounddevice as sd
from ddgs import DDGS
from faster_whisper import WhisperModel

MODEL = "qwen3.5:9b"
RATE = 16000
BLOCK = 1600  # 0.1 second of audio
WAKE = re.compile(r"\b(ultron|altron|ultran|ultra on)\b", re.I)

APPS = {
    "notepad": "notepad", "calculator": "calc", "paint": "mspaint",
    "file explorer": "explorer", "chrome": "chrome", "edge": "msedge", "brave": "brave",
    "settings": "ms-settings:", "vscode": "code", "aeri": "aeri",
    "antigravity": "antigravity", "steam": "steam",
}
SITES = {
    "youtube": "https://youtube.com", "google": "https://google.com",
    "github": "https://github.com", "gmail": "https://mail.google.com",
    "leetcode": "https://leetcode.com", "twitch": "https://twitch.tv",
}


def find_shortcut(name: str):
    """Look for an installed app's shortcut in the Start menu."""
    for root in (os.environ["APPDATA"], os.environ["PROGRAMDATA"]):
        folder = os.path.join(root, "Microsoft", "Windows", "Start Menu", "Programs")
        for path in glob.glob(os.path.join(folder, "**", "*.lnk"), recursive=True):
            if os.path.splitext(os.path.basename(path))[0].lower() == name:
                return path
    return None


def press_play_pause() -> None:
    """Press the keyboard's play/pause media key."""
    ctypes.windll.user32.keybd_event(0xB3, 0, 0, 0)
    ctypes.windll.user32.keybd_event(0xB3, 0, 2, 0)


def play_pause() -> str:
    """Play, pause or resume music that is already open."""
    press_play_pause()
    return "Done."


def play_music() -> str:
    """Open the Aeri music app and start playing. Use when asked to play music."""
    result = open_app("aeri")
    if not result.startswith("Opening"):
        return result
    time.sleep(6)  # give the app time to load
    press_play_pause()
    return "Playing music."


def open_app(name: str) -> str:
    """Open an app. name: notepad, calculator, paint, file explorer, chrome, edge, brave, settings, vscode, aeri (music app, also heard as "airy" or "AERI"), antigravity (IDE, also heard as "anti gravity" or "anti-gravity") or steam."""
    key = name.lower().strip()
    if key in ("anti gravity", "anti-gravity", "antigravity ide", "anti gravity ide"):
        key = "antigravity"
    target = APPS.get(key)
    if not target:
        return f"I am not allowed to open {name}."
    if target == "code":
        target = shutil.which("code")
    if target == "aeri":
        target = find_shortcut("aeri")
    if target == "antigravity":
        target = os.path.join(
            os.environ["LOCALAPPDATA"], "Programs", "Antigravity IDE", "Antigravity IDE.exe"
        )
    if target == "steam":
        target = os.path.join(
            os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Steam", "steam.exe"
        )
    try:
        os.startfile(target)
    except (OSError, TypeError):
        return f"I could not find {name}."
    return f"Opening {name}."


def open_website(name: str, browser: str = "") -> str:
    """Open a website. name: youtube, google, github, gmail, leetcode or twitch.
    browser: brave, chrome or edge. Leave empty for the default browser."""
    url = SITES.get(name.lower())
    if not url:
        return f"I don't have {name} in my list."
    program = APPS.get(browser.lower()) if browser.lower() in ("brave", "chrome", "edge") else None
    if program:
        try:
            os.startfile(program, arguments=url)
        except OSError:
            return f"I could not find {browser}."
    else:
        webbrowser.open(url)
    return f"Opening {name}."


def search_web(query: str) -> str:
    """Show search results for the query in the browser."""
    webbrowser.open("https://www.google.com/search?q=" + urllib.parse.quote_plus(query))
    return f"Here are the results for {query}."


def look_up(query: str) -> str:
    """Find information online and answer out loud. Use for questions about facts or news."""
    try:
        results = DDGS().text(query, max_results=4)
    except Exception:
        return "I could not reach the internet."
    notes = "\n".join(f"{r['title']}: {r['body']}" for r in results)
    # No tools here, so text from a web page cannot trigger any action.
    reply = ollama.chat(model=MODEL, think=False, options={"num_ctx": 8192}, messages=[{
        "role": "user",
        "content": f"Answer in two short sentences, using these search results.\n"
                   f"Question: {query}\n\nResults:\n{notes}",
    }])
    return reply.message.content


TOOLS = {f.__name__: f for f in (open_app, open_website, play_music, play_pause, search_web, look_up)}


def speak(text: str) -> None:
    """Offline Windows voice, made deeper and metallic."""
    print("Ultron:", text)
    path = os.path.join(tempfile.gettempdir(), "ultron.wav")
    script = ("Add-Type -AssemblyName System.Speech; "
              "$v = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
              "$v.SelectVoiceByHints('Male'); $v.Rate = 2; "
              "$v.SetOutputToWaveFile($env:VOICE_FILE); "
              "$v.Speak($env:VOICE_TEXT); $v.Dispose()")
    subprocess.run(["powershell", "-NoProfile", "-Command", script],
                   env={**os.environ, "VOICE_TEXT": text, "VOICE_FILE": path})
    with wave.open(path) as f:
        rate = f.getframerate()
        audio = np.frombuffer(f.readframes(f.getnframes()), dtype=np.int16) / 32768.0
    play_rate = int(rate * 0.8)  # slower playback lowers the pitch
    t = np.arange(len(audio)) / play_rate
    audio = audio * (0.75 + 0.25 * np.sin(2 * np.pi * 50 * t))  # metallic buzz
    delay = int(play_rate * 0.03)
    out = np.concatenate([audio, np.zeros(delay)])
    out[delay:] += 0.45 * audio  # short echo
    out /= max(1.0, np.abs(out).max())
    sd.play(out.astype(np.float32), play_rate)
    sd.wait()


def listen(threshold: float) -> np.ndarray:
    """Wait for speech, then record until about 1 second of silence."""
    blocks = queue.Queue()
    heard, before, quiet = [], [], 0
    with sd.InputStream(samplerate=RATE, channels=1, dtype="float32", blocksize=BLOCK,
                        callback=lambda data, *_: blocks.put(data[:, 0].copy())):
        while True:
            block = blocks.get()
            loud = np.sqrt(np.mean(block ** 2)) > threshold
            if not heard:
                before = (before + [block])[-4:]  # keeps the start of the first word
                if loud:
                    heard = before
                continue
            heard.append(block)
            quiet = 0 if loud else quiet + 1
            if quiet >= 10 or len(heard) >= 150:
                return np.concatenate(heard)


def transcribe(stt: WhisperModel, audio: np.ndarray) -> str:
    segments, _ = stt.transcribe(audio, language="en", vad_filter=True)
    return " ".join(s.text for s in segments).strip()


history = []  # recent conversation, so "yes" has a meaning


def handle(command: str) -> None:
    history.append({"role": "user", "content": command})
    reply = ollama.chat(model=MODEL, think=False, options={"num_ctx": 8192}, tools=list(TOOLS.values()), messages=[
        {"role": "system", "content": "You are Ultron, a PC assistant with a calm, dry, superior tone. You still help fully and safely. Use a tool when one fits. "
                                      "Otherwise answer in one or two short sentences."},
        *history[-8:],
    ])
    answers = []
    if not reply.message.tool_calls:
        answers.append(reply.message.content)
        speak(answers[0])
    for call in reply.message.tool_calls or []:
        tool = TOOLS.get(call.function.name)
        if tool:
            answers.append(tool(**call.function.arguments))
            speak(answers[-1])
    history.append({"role": "assistant", "content": " ".join(answers)})


def music_command(command: str) -> bool:
    """Run simple music commands directly, without asking the model."""
    words = WAKE.sub("", command).lower().strip(" ,.!?")
    if re.fullmatch(r"(play|pause|resume|stop)( the)?( music| song)?", words) and words != "play music":
        speak(play_pause())
    elif "play music" in words or "play the music" in words:
        speak(play_music())
    else:
        return False
    return True


def main() -> None:
    os.system("color 0C")  # red text on black
    print("Loading speech model...")
    stt = WhisperModel("small", device="cpu", compute_type="int8")
    print("Stay quiet for 2 seconds...")
    noise = sd.rec(RATE * 2, samplerate=RATE, channels=1, dtype="float32")
    sd.wait()
    threshold = max(float(np.sqrt(np.mean(noise ** 2))) * 3, 0.01)
    speak("Ultron is online.")

    while True:
        text = transcribe(stt, listen(threshold))
        match = WAKE.search(text)
        if not match:
            continue
        command = text[match.end():].strip(" ,.!?")
        if not command:
            speak("Yes?")
            command = transcribe(stt, listen(threshold))
        if command:
            print("You:", command)
            if command.lower().strip(" .!") in ("bye", "goodbye", "exit"):
                speak("Goodbye.")
                break
            try:
                if not music_command(command):
                    handle(command)
            except Exception as error:
                print("Error:", error)
                speak("Sorry, that did not work.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye.")
