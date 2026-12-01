<div align="center">

# 🗄️ DBMS AI Clipboard Assistant

**Copy a DBMS question → get back pure, executable SQL on your clipboard.**

Runs 100% locally. No cloud APIs. No API keys. No database install.

[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078D6?logo=windows&logoColor=white)](#requirements)
[![Python](https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white)](#requirements)
[![Ollama](https://img.shields.io/badge/engine-Ollama%20(local)-000000?logo=ollama&logoColor=white)](https://ollama.com)
[![Model](https://img.shields.io/badge/model-qwen2.5--coder%3A7b-6E56CF)](https://ollama.com/library/qwen2.5-coder)
[![Privacy](https://img.shields.io/badge/privacy-100%25%20local-2EA043)](#privacy)
[![License](https://img.shields.io/badge/license-personal%20%2F%20educational-lightgrey)](#license)

</div>

---

## Table of Contents

- [What it does](#what-it-does)
- [Features](#features)
- [Project structure](#project-structure)
- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Quick start (git clone)](#quick-start-git-clone)
- [Usage](#usage)
  - [Terminal Mode](#terminal-mode)
  - [Background Mode](#background-mode)
  - [Stopping Background Mode](#stopping-background-mode)
- [Configuration](#configuration)
- [Error handling](#error-handling)
- [Limitations](#limitations)
- [Privacy](#privacy)
- [License](#license)

---

## What it does

Paste a DBMS question — optionally with table schemas and sample output —
and get back **only the SQL query**, copied straight to your clipboard.
No explanations, no markdown, no code fences. Just the query, ready to
paste wherever you need it.

All generation happens through [Ollama](https://ollama.com) running a local
code model (`qwen2.5-coder:7b`) on `http://localhost:11434`. Nothing is sent
anywhere else.

---

## Features

| | |
|---|---|
| 🖥️ **Terminal Mode** | Interactive console — paste a question, get SQL printed + copied, repeat for as many questions as you like in one session. |
| 🤫 **Background Mode** | Runs silently, no window. Watches your clipboard and auto-replaces any copied DBMS question with generated SQL. |
| 🔒 **100% local** | Every call goes to `localhost:11434` (your own Ollama server). No cloud APIs, no keys, nothing leaves your machine. |
| 🧹 **Clean output only** | The model is instructed to return nothing but a valid SQL statement — ever. |
| 🔁 **Loop-safe** | Recognizes its own generated SQL so it never reprocesses its own clipboard output. |
| ⚙️ **One continuous process** | Background Mode is a single long-lived process — not a new one per clipboard change — started by `Background.bat`, stopped cleanly by `Stop.bat`. |

---

## Project Structure

```
DBMS-BOT/
├── dbms_bot.py        # Core logic: Ollama calls, clipboard handling, both modes
├── Terminal.bat        # Launches interactive Terminal Mode
├── Background.bat       # Launches silent Background Mode
├── Stop.bat              # Stops the Background Mode process
├── requirements.txt    # Python dependencies
└── README.md            # This file
```

---

## How It Works

```
 Your DBMS question
        │
        ▼
 ┌─────────────────┐      localhost:11434      ┌──────────────────────┐
 │  dbms_bot.py    │ ────────────────────────▶ │  Ollama               │
 │  (terminal or   │                            │  qwen2.5-coder:7b    │
 │   background)   │ ◀──────────────────────── │  (runs on your PC)   │
 └─────────────────┘      raw SQL response      └──────────────────────┘
        │
        ▼
 clean_sql() strips fences / labels
        │
        ▼
 pyperclip.copy(sql)  →  📋 clipboard
```

1. You copy (or paste, in Terminal Mode) a DBMS question.
2. It's sent to the local Ollama model with a system prompt instructing it
   to act as an expert SQL/DBMS assistant.
3. The raw response is cleaned — any stray ```` ```sql ```` fences or labels
   like `SQL:` are stripped — leaving only the SQL statement.
4. The SQL is copied to your clipboard with `pyperclip`.

### AI behavior

The model is instructed to:
- Understand SQLite syntax.
- Carefully read table/column names and never invent ones that aren't given.
- Correctly handle joins, nested/sub-queries, aggregate functions, `GROUP BY`,
  `HAVING`, `ORDER BY`, and set operations.
- Return **only** an executable SQL query, ending in a semicolon — nothing
  else.
- Run at `temperature 0` for consistent, repeatable answers.

---

## Requirements

- **Windows 10/11**
- **Python 3.9+** (tested with the `py` launcher — see the note below if
  `python` isn't on your PATH)
- **[Ollama](https://ollama.com/download)** installed and running locally
- The `qwen2.5-coder:7b` model pulled in Ollama
- Python package: `pyperclip` (listed in `requirements.txt`)

---

## Quick Start (git clone)

```bash
# 1. Clone the repo
git clone https://github.com/Elaiyavan-k/DBMS-AI-Clipboard-Assistant
cd DBMS-AI-Clipboard-Assistant

# 2. Install Ollama (if you haven't already) from https://ollama.com/download,
#    then pull the model (~4-5 GB, one-time download)
ollama pull qwen2.5-coder:7b

# 3. Make sure the Ollama server is running
#    (skip if it already runs as a background service on your machine)
ollama serve

# 4. Install the one Python dependency
py -3 -m pip install -r requirements.txt

# 5. Run it
py -3 dbms_bot.py terminal
```

Or just double-click `Terminal.bat` / `Background.bat` after step 4 — no
command line needed from there on.

> If `python`/`pip` on your system resolves to an unrelated environment
> (e.g. a venv with no `pip`), use the `py` launcher as shown above — it
> reliably finds your real Python install on Windows. The included `.bat`
> files already call `py -3` / `pyw -3` for this reason.

---

## Usage

### Terminal Mode

Double-click **`Terminal.bat`** (or run `py -3 dbms_bot.py terminal`).

```
============================================================
 DBMS AI Clipboard Assistant - Terminal Mode
 Model: qwen2.5-coder:7b
 Paste a DBMS question below. Type 'exit' to quit.
============================================================

Enter question (end with an empty line):
Find all orders issued by the salesman 'Paul Adam'. Return ord_no,
purch_amt, ord_date, customer_id and salesman_id.

Generating SQL...

SELECT ord_no, purch_amt, ord_date, customer_id, salesman_id
FROM orders
WHERE salesman_id = (SELECT salesman_id FROM salesman WHERE name = 'Paul Adam');

[Copied to clipboard]
```

- Paste your question, then press **Enter on an empty line** to submit it.
- The generated SQL is printed and copied to your clipboard immediately.
- Keep going — ask as many questions as you want in the same session.
- Type `exit` (and press Enter) to quit.

### Background Mode

Double-click **`Background.bat`**.

- Starts `dbms_bot.py` in `background` mode with **no visible console
  window**, as a single continuous process, and writes its process ID to
  `bot.pid`.
- From then on, just copy a DBMS question (with schema/sample output if
  relevant) anywhere on your system — the bot detects it, generates the
  SQL, and **replaces your clipboard contents** with the SQL automatically.
- Polls the clipboard roughly once per second and ignores:
  - text that doesn't look like a DBMS question,
  - SQL it just generated (so it never reprocesses its own output),
  - starting a second instance while one is already active (it checks for
    `bot.pid` first).
- Running `Background.bat` again while a bot is already running warns you
  to stop it first instead of starting a duplicate.

### Stopping Background Mode

Double-click **`Stop.bat`**. It reads the saved `bot.pid`, terminates that
process, and removes the PID file.

---

## Configuration

All configuration lives at the top of `dbms_bot.py`:

| Setting | Default | Description |
|---|---|---|
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Ollama's local generate endpoint |
| `MODEL` | `qwen2.5-coder:7b` | The Ollama model used for generation |
| `POLL_INTERVAL` | `1.0` | Seconds between clipboard checks in Background Mode |

To use a different locally-pulled model, change `MODEL` and make sure you've
run `ollama pull <model-name>` for it first.

---

## Error Handling

- **Ollama not running / unreachable:** both modes catch connection errors
  and print a clear message (Terminal Mode) or silently skip that cycle and
  keep watching (Background Mode) rather than crashing.
- **Empty model response:** Terminal Mode reports it instead of copying an
  empty clipboard.
- **Duplicate background process:** `Background.bat` refuses to start a
  second instance if `bot.pid` already exists.

---

## Limitations

- `is_probable_dbms_question()` in `dbms_bot.py` uses a keyword heuristic
  (looking for words like `select`, `table`, `join`, `schema`, etc.) to
  decide whether clipboard text is a DBMS question worth sending to the
  model. It's intentionally simple and may occasionally miss an oddly
  phrased question or trigger on unrelated text containing one of those
  keywords.
- Generated SQL targets **SQLite syntax** by default (per the system
  prompt) — for a different dialect, adjust `SYSTEM_PROMPT` in
  `dbms_bot.py`.
- No GUI, by design — this is meant to be minimal and run invisibly in the
  background or in a plain terminal.

---

## Privacy

Everything — the question text and the generated SQL — stays on your
machine. The only network call is to `localhost:11434` (your own Ollama
server). No data is sent to any third-party or cloud service.

---

## License

For personal/educational use. Adapt freely.
