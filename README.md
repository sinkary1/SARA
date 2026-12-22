# SARA — Smart Autonomous Reasoning Assistant

**Current Version:** `v0.2.0` (Smart Desktop Assistant)

SARA is a local-first Windows desktop AI assistant designed to stay completely under your control. It combines local LLM conversations via [Ollama](https://ollama.com/) (`qwen3:8b`) with persistent JSON memory, Windows application/shortcut launching, window closing, and system information commands—without cloud dependencies or unapproved autonomous actions.

---

## Implemented Features

### v0.1 — Foundation
- Modular Python service architecture (`config.py`, `services/`, `sara/`)
- Local AI integration via Ollama HTTP API (`http://localhost:11434/api/chat`)
- Persistent JSON memory (`data/memory.json`) for remembering, recalling, listing, forgetting, and clearing facts
- Windows Start Menu application discovery and launching (`AppService`)
- Game/app `.lnk` and `.url` shortcut discovery and launching (`ShortcutService`)
- Closing visible application windows (`CommandService`)
- System metrics: CPU, RAM, C: drive storage, and battery status
- One-click launcher (`START_SARA.bat`)

### v0.2 — Smart Desktop Assistant
- **Natural-language & flexible command handling:** Supports conversational variants and trailing punctuation for system queries and commands
- **Automatic memory detection:** Detects statements such as `My favorite game is Marvel Rivals.` or `My name is ...`
- **Short-term conversation context:** `AIService` maintains up to the latest 10 messages; if a `what is my ...` query is not in permanent memory, SARA falls back to the AI using conversation context
- **Improved application control:** Remembers the last opened application and resolves references like `close it`, `close that`, `close this`, `close the app`, `close the application`, or `close the program`
- **Expanded system commands:** Current time, today's date, operating system version, local IP address, CPU usage, RAM usage, C: drive storage, and battery level/charging status
- **Graceful error handling:** Handles offline Ollama, invalid JSON/missing config, unknown apps/windows, incomplete commands, and `Ctrl+C` / EOF exits without crashing
- **Automated `pytest` suite:** Unit and integration tests covering all services and main routing logic

---

## Project Architecture

```text
SARA/
├── .venv/                      # Local Python virtual environment (gitignored)
├── config/
│   └── assistant.json          # Assistant metadata configuration
├── data/
│   └── memory.json             # Persistent user memory (gitignored)
├── sara/
│   ├── __init__.py
│   ├── bootstrap.py
│   ├── constants.py
│   ├── state.py                # SystemState enum
│   └── version.py              # Version metadata (0.2.0)
├── services/
│   ├── ai_service.py           # Local Ollama chat client + short-term history
│   ├── app_service.py          # Windows Get-StartApps discovery and launcher
│   ├── command_service.py      # System commands, open/close routing, last-app context
│   ├── memory_service.py       # Persistent JSON memory CRUD
│   ├── shortcut_service.py     # .lnk / .url shortcut discovery and launcher
│   └── system_service.py       # Running window & process inspection helpers
├── tests/
│   ├── test_commands.py        # CommandService unit tests
│   ├── test_config.py          # ConfigManager unit tests
│   ├── test_sara.py            # Main loop & input-routing integration tests
│   └── test_shortcuts.py       # ShortcutService unit tests
├── config.py                   # Configuration loader
├── sara.py                     # Main CLI entry point
├── test_ai.py                  # AIService unit tests
├── test_app.py                 # AppService unit tests
├── test_memory.py              # MemoryService unit tests
├── test_system.py              # SystemService unit tests
├── requirements.txt            # Python dependencies
├── START_SARA.bat              # Windows CMD launcher
├── .gitignore
└── README.md
```

---

## Requirements

- **Operating System:** Windows 11
- **Python:** 3.13.7 (or compatible Python 3.13+)
- **AI Runtime:** [Ollama](https://ollama.com/) running locally on `http://localhost:11434`
- **AI Model:** `qwen3:8b`
- **Python Packages:** `psutil`, `pytest` (listed in `requirements.txt`)

---

## Setup Instructions (Windows CMD)

### 1. Clone the Repository and Switch to `v0.2`

```cmd
git clone https://github.com/sinkary1/SARA.git
cd SARA
git checkout v0.2
```

### 2. Create and Activate the Virtual Environment

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

### 3. Install Python Dependencies

```cmd
pip install -r requirements.txt
```

### 4. Install Ollama and Pull `qwen3:8b`

1. Download and install Ollama for Windows from https://ollama.com/.
2. Pull the required model:

```cmd
ollama pull qwen3:8b
```

3. Ensure Ollama is running (`ollama serve` or the Ollama desktop app) before using AI chat features.

---

## Running SARA

Option 1 — Double-click or run the batch file:

```cmd
START_SARA.bat
```

Option 2 — Run from Windows CMD with the virtual environment activated:

```cmd
.venv\Scripts\activate.bat
python sara.py
```

Type `exit` (or press `Ctrl+C`) to close SARA.

---

## Running Tests

Run the complete automated test suite from the project root (with `.venv` activated):

```cmd
python -m pytest -v
```

All unit and integration tests mock Ollama HTTP calls, PowerShell `Get-StartApps`, Windows window-closing calls, and `os.startfile`, and use temporary directories (`tmp_path`) so your real `data/memory.json` and running desktop applications are never modified.

### Manual Verification Checklist
Because automated unit tests mock OS and network boundaries, verify the following manually in a live Windows 11 + Ollama environment when needed:
1. Launching `sara.py` and receiving a live response from `qwen3:8b` via `http://localhost:11434/api/chat`.
2. Opening a real installed Windows app (e.g., `open calculator`) and closing it with `close it`.
3. Launching a `.lnk` or `.url` shortcut from your configured shortcuts folder.
4. Checking live `cpu`, `ram`, `storage`, `battery`, `local ip`, `time`, `date`, and `os` output.

---

## Available Commands

### Memory Commands
| Command Example | Description |
|---|---|
| `remember my favorite game is Marvel Rivals` | Explicitly save a key/value fact to `data/memory.json` |
| `My name is ...` / `My favorite color is ...` | Automatically detect and save `my ... is ...` statements |
| `what is my favorite game?` / `what's my name?` | Recall saved memory (falls back to AI context if not saved) |
| `show memory` / `what do you remember` | List all saved memory entries |
| `forget my favorite game` | Delete a specific memory entry |
| `clear memory` / `clear all memory` / `forget everything` | Erase all saved permanent memory |

### Application & Window Commands
| Command Example | Description |
|---|---|
| `open calculator` | Launch an installed Windows application or shortcut (exact or partial match) |
| `close calculator` | Close a visible window whose title matches the target |
| `close it` / `close that` / `close the application` | Close the last application opened by SARA |

### System Information Commands
| Command Examples | Description |
|---|---|
| `time`, `what time is it`, `current time` | Display the current local time |
| `date`, `what is today's date`, `current date` | Display today's date |
| `os`, `operating system`, `what windows am i using` | Display OS name and version |
| `ip`, `local ip`, `what's my ip` | Display the local IPv4 address |
| `cpu`, `cpu usage`, `how much cpu` | Display current CPU utilization |
| `ram`, `memory usage`, `how much ram` | Display used and total RAM |
| `storage`, `disk space`, `free space` | Display C: drive free, used, and total space |
| `battery`, `battery level`, `battery status` | Display battery percentage and charger status |

### General Conversation & Exit
- Any other prompt is sent to `AIService` (`qwen3:8b`) with short-term conversation context.
- Type `exit` to quit SARA.

---

## Current Limitations

- **Text CLI only:** Voice input/output is planned for `v0.3`, not yet implemented.
- **Windows-specific desktop controls:** App discovery (`Get-StartApps`), `os.startfile`, and `ctypes.windll.user32` window management require Windows.
- **Configured shortcut folder:** `ShortcutService` uses a local path configured in `services/shortcut_service.py`; if that folder does not exist, shortcut discovery is skipped with a warning.
- **Window title matching:** `close <app>` matches visible window titles by substring and sends `WM_CLOSE` to the first matching window.
- **Synchronous AI responses:** Ollama requests use `stream: false`, so long replies print once generation completes.
- **`SystemService` standalone:** `services/system_service.py` provides running-window and process inspection utilities and tests, and is not yet integrated into `CommandService`.

---

## Roadmap

| Version | Objective |
|---|---|
| v0.1 | Foundation |
| v0.2 | Smart Desktop Assistant |
| v0.3 | Voice SARA |
| v0.4 | Personal Memory |
| v0.5 | Computer Control |
| v0.6 | Intelligent Task Execution |
| v0.7 | Context Awareness |
| v0.8 | Personality & UX |
| v0.9 | Stability & Security |
| v1.0 | SARA proper release |
