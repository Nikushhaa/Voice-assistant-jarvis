"""
config.py — JARVIS Central Configuration
=========================================
Single source of truth for all settings across the system.
Edit this file to customize JARVIS behaviour without touching logic.
"""

from __future__ import annotations
import os
from pathlib import Path

# ── Project root ──────────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent
LOGS_DIR = ROOT_DIR / "logs"
PLUGINS_DIR = ROOT_DIR / "plugins"
LOGS_DIR.mkdir(exist_ok=True)

# ── Wake words ────────────────────────────────────────────────────────────────
WAKE_WORDS: list[str] = [
    "jarvis",
    "джарвис",
    "ჯარვისი",
    "jarvisi",
    "jarvis",       # common mis-recognition
    "harvey",       # mis-recognition fallback
]

# ── Speech recognition ────────────────────────────────────────────────────────
SR_LANGUAGES: list[str] = ["en-US", "ru-RU", "ka-GE"]
SR_ENERGY_THRESHOLD: int = 300
SR_DYNAMIC_ENERGY: bool = True
SR_PAUSE_THRESHOLD: float = 0.6       # seconds of silence = end of phrase
SR_LISTEN_TIMEOUT: float = 5.0        # max wait for speech to start
SR_PHRASE_LIMIT: float = 8.0          # max phrase duration
SR_CALIBRATION_DURATION: float = 0.8  # ambient noise calibration once at startup

# ── Text-to-speech ────────────────────────────────────────────────────────────
TTS_ENGINE: str = "pyttsx3"           # "pyttsx3" | "gtts"
TTS_RATE: int = 175                   # words per minute
TTS_VOLUME: float = 0.95              # 0.0 – 1.0
TTS_VOICE_GENDER: str = "male"        # "male" | "female"

# JARVIS personality responses
RESPONSES = {
    "ready":       ["Yes, sir.", "Ready, sir.", "Online and ready.", "How can I help?"],
    "done":        ["Done, sir.", "Completed.", "Task complete.", "All done, sir."],
    "unknown":     ["I didn't quite get that, sir.", "Could you repeat that?", "Pardon?"],
    "thinking":    ["On it, sir.", "Let me handle that.", "Right away, sir."],
    "error":       ["Something went wrong, sir.", "I encountered an error."],
    "greeting":    ["Good to see you, sir. JARVIS online.", "All systems operational."],
    "farewell":    ["Goodbye, sir. Shutting down.", "See you next time, sir."],
    "no_internet": ["No internet connection, sir."],
}

# ── Application paths (Windows defaults) ──────────────────────────────────────
APP_PATHS: dict[str, list[str]] = {
    "chrome": [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ],
    "spotify": [
        r"C:\Users\{user}\AppData\Roaming\Spotify\Spotify.exe",
        r"C:\Program Files\Spotify\Spotify.exe",
    ],
    "vscode": [
        r"C:\Users\{user}\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        r"C:\Program Files\Microsoft VS Code\Code.exe",
    ],
    "notepad": [r"C:\Windows\System32\notepad.exe"],
    "explorer": [r"C:\Windows\explorer.exe"],
    "calculator": [r"C:\Windows\System32\calc.exe"],
    "terminal": [
        r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        r"C:\Windows\System32\cmd.exe",
    ],
    "taskmgr": [r"C:\Windows\System32\Taskmgr.exe"],
    "discord": [
        r"C:\Users\{user}\AppData\Local\Discord\Update.exe",
    ],
    "telegram": [
        r"C:\Users\{user}\AppData\Roaming\Telegram Desktop\Telegram.exe",
    ],
    "steam": [
        r"C:\Program Files (x86)\Steam\Steam.exe",
    ],
}

# ── URLs ──────────────────────────────────────────────────────────────────────
URLS = {
    "youtube":    "https://www.youtube.com",
    "google":     "https://www.google.com",
    "github":     "https://www.github.com",
    "spotify":    "https://open.spotify.com",
    "gmail":      "https://mail.google.com",
    "maps":       "https://maps.google.com",
    "reddit":     "https://www.reddit.com",
    "netflix":    "https://www.netflix.com",
    "chatgpt":    "https://chat.openai.com",
    "news":       "https://news.google.com",
}

# ── AI / Claude API ───────────────────────────────────────────────────────────
AI_MODEL: str = "claude-sonnet-4-6"
AI_MAX_TOKENS: int = 512
AI_SYSTEM_PROMPT: str = (
    "You are JARVIS, a highly intelligent AI assistant inspired by Iron Man. "
    "You are concise, professional, and address the user as 'sir'. "
    "When asked to perform computer actions, reply with a JSON action block. "
    "Otherwise answer naturally in 1-3 sentences max. "
    "Respond ONLY in the same language the user speaks."
)
AI_CONTEXT_LIMIT: int = 20  # max conversation turns to keep

# ── System monitoring ─────────────────────────────────────────────────────────
MONITOR_INTERVAL: float = 2.0         # seconds between metric polls

# ── Reminders ─────────────────────────────────────────────────────────────────
MAX_REMINDERS: int = 50

# ── Startup / autorun ─────────────────────────────────────────────────────────
AUTOSTART_ENABLED: bool = False        # set True to register with Windows startup
STARTUP_SOUND: bool = True

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_FILE: Path = LOGS_DIR / "jarvis.log"
LOG_LEVEL: str = "INFO"               # DEBUG | INFO | WARNING | ERROR
LOG_MAX_BYTES: int = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT: int = 3