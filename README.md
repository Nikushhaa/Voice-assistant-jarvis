# JARVIS — Iron Man–style AI Desktop Assistant

```
  ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
  ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
  ██║███████║██████╔╝██║   ██║██║███████╗
  ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
  Version 5.0.0 — Just A Rather Very Intelligent System
```

A fully modular, professional-grade voice AI assistant for Windows/Linux/macOS.
Inspired by Iron Man's JARVIS — responds to your voice, controls your computer,
answers questions with AI, and expands with plugins.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Set your Anthropic API key for AI brain features
export ANTHROPIC_API_KEY=sk-ant-...   # Linux/macOS
set ANTHROPIC_API_KEY=sk-ant-...      # Windows CMD

# 3. Run JARVIS
python main.py
```

Then say:  **"Jarvis, open Chrome"**

---

## Voice Commands

| Category | Example commands |
|---|---|
| **Apps** | "Jarvis open Chrome" · "Jarvis open Spotify" · "Jarvis open VS Code" |
| **Web** | "Jarvis open YouTube" · "Jarvis search Google for Python tutorials" |
| **Music** | "Jarvis I want to listen to music" → opens Spotify |
| **System** | "Jarvis what is my CPU usage" · "Jarvis system status" |
| **Screenshot** | "Jarvis take a screenshot" |
| **Reminders** | "Jarvis remind me in 20 minutes to drink water" |
| **Files** | "Jarvis open files" · "Jarvis list desktop files" |
| **Window** | "Jarvis minimize all windows" · "Jarvis lock screen" |
| **AI Chat** | "Jarvis what is machine learning?" · Any open-ended question |
| **Session** | "Jarvis session info" · "Jarvis clear context" |
| **Shutdown** | "Jarvis goodbye" |

### Wake words recognised
- `Jarvis`
- `Джарвис`
- `ჯარვისი`
- `Jarvisi`

---

## Project Structure

```
jarvis/
│
├── main.py                  ← Entry point (run this)
├── requirements.txt
├── README.md
│
├── jarvis/                  ← Core package
│   ├── __init__.py
│   ├── config.py            ← All settings in one place
│   ├── logger.py            ← Colour console + rotating file log
│   ├── voice.py             ← Background mic listener, wake-word detection
│   ├── speech.py            ← Text-to-speech (pyttsx3), personality responses
│   ├── commands.py          ← Intent registry + NLU dispatcher (V3)
│   ├── actions.py           ← All computer control functions (V2/V5)
│   ├── brain.py             ← Claude API integration + conversation memory (V4)
│   ├── reminders.py         ← Timer/reminder system (V5)
│   ├── monitor.py           ← Background CPU/RAM/disk monitor (V5)
│   ├── plugins.py           ← Auto-discover plugin loader (V5)
│   ├── autostart.py         ← Windows startup registration (V5)
│   └── assistant.py         ← Main JarvisAssistant orchestrator
│
├── plugins/                 ← Drop .py files here to extend JARVIS
│   └── example_plugin.py
│
└── logs/
    └── jarvis.log           ← Auto-created rotating log
```

---

## Version History

### V1 — Smart Voice Foundation
- Always-running background microphone listener
- Single calibration at startup (no repeated delays)
- Multi-language wake word detection (Russian, English, Georgian)
- Personality TTS responses ("Yes, sir", "Done, sir", etc.)
- Modular architecture from day one

### V2 — Computer Control
- Application launcher with path resolution
- Browser & URL control
- Keyboard shortcuts via pyautogui
- File Explorer integration
- Window minimise, lock screen, shutdown/restart

### V3 — Natural Language Understanding
- Intent detection with keyword scoring (no exact-match required)
- Synonyms: "browser" / "internet" / "chrome" all open Chrome
- Command categories with priority system
- Extensible: add new intents in one line

### V4 — AI Brain
- Claude API integration (claude-sonnet-4-6)
- Persistent conversation history within session
- AI decides when to execute actions vs. answer conversationally
- Context reset command
- Session summary

### V5 — Futuristic Assistant
- System monitoring (CPU, RAM, disk, battery) in background thread
- Screenshot capture saved to Desktop
- Timer/reminder system with natural language parsing
- Plugin architecture (drop .py into plugins/ folder)
- Windows autostart registration
- Structured rotating log file
- Graceful signal handling (Ctrl+C)

---

## Adding a Plugin

Create `plugins/my_plugin.py`:

```python
from jarvis.commands import Intent, register_intent
import jarvis.actions as actions

def register(dispatcher) -> None:
    register_intent(Intent(
        name="open_my_project",
        triggers=["my project", "open project", "work"],
        handler=lambda text: actions.open_file_explorer("C:/Projects/MyApp"),
        priority=2,
    ))
```

That's it — JARVIS auto-loads it on next startup.

---

## Configuration

Edit `jarvis/config.py` to change:
- `WAKE_WORDS` — add your own activation phrases
- `APP_PATHS` — add paths to your applications
- `TTS_RATE` — speaking speed
- `AI_SYSTEM_PROMPT` — JARVIS personality
- `AUTOSTART_ENABLED` — run on Windows startup
- `SR_ENERGY_THRESHOLD` — microphone sensitivity

---

## Troubleshooting

**"Microphone not found"**
→ Check `pip install pyaudio` installed correctly; on Windows use `pipwin`.

**JARVIS doesn't understand me**
→ Speak clearly after "Jarvis". Increase `SR_ENERGY_THRESHOLD` in config if background noise is high.

**App doesn't open**
→ Add/fix the path in `APP_PATHS` in `config.py`.

**AI brain not working**
→ Set `ANTHROPIC_API_KEY` environment variable.

---

## Requirements

- Python 3.9+
- Microphone
- Internet connection (for speech recognition + AI brain)
- Windows 10/11 recommended (Linux/macOS supported with minor differences)