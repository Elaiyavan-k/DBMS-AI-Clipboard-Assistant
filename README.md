# DBMS AI Clipboard Assistant

A minimal, local-only Windows clipboard assistant that turns copied DBMS
questions into ready-to-use SQL. Paste a question (optionally with table
schemas and sample output), and it returns **only the SQL query** — copied
straight to your clipboard. No cloud APIs, no API keys, no database engine
required.

It runs entirely on your machine using [Ollama](https://ollama.com) and a
local code model (`qwen2.5-coder:7b`).

---

## Features

- **Two modes:**
  - **Terminal Mode** — an interactive console where you paste a question
    and get the SQL printed + copied, repeatedly, in one session.
  - **Background Mode** — runs silently with no window, watches your
    clipboard, and automatically replaces any copied DBMS question with its
    generated SQL.
- **100% local** — all AI generation happens through Ollama's local API
  (`http://localhost:11434`). Nothing leaves your machine.
- **Clean output only** — the model is instructed to return nothing but
  executable SQL: no explanations, no markdown, no code fences.
- **Loop-safe** — Background Mode recognizes its own generated SQL and
  copied questions so it never reprocesses its own output or gets stuck in
  a clipboard loop.
- **One continuous process** — Background Mode runs as a single long-lived
  process (not a new process per clipboard change), started by
  `Background.bat` and stopped cleanly by `Stop.bat`.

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

1. You copy (or paste, in Terminal Mode) a DBMS question — optionally
   including table names, column schemas, and sample output.
2. The question is sent to a local Ollama model (`qwen2.5-coder:7b`) running
   on `http://localhost:11434`, with a system prompt instructing it to act
   as an expert SQL/DBMS assistant.
3. The model's raw response is cleaned (any stray markdown fences or labels
   like `SQL:` are stripped) so only the SQL statement remains.
4. The SQL is copied to your clipboard with `pyperclip`, ready to paste
   anywhere.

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
- **Python 3.9+** (tested with the `py` launcher; see Installation notes
  below if `python` isn't on your PATH)
- **[Ollama](https://ollama.com/download)** installed and running locally
- The `qwen2.5-coder:7b` model pulled in Ollama
- Python package: `pyperclip` (listed in `requirements.txt`)

---

## Installation

1. **Install Python** from [python.org](https://www.python.org/downloads/)
   (check "Add python.exe to PATH" during setup), or via the Microsoft
   Store.

2. **Install Ollama** from [ollama.com](https://ollama.com/download).

3. **Pull the model** (one-time download, ~4-5 GB):
   ```
   ollama pull qwen2.5-coder:7b
   ```

4. **Start the Ollama server** (skip this if Ollama already runs as a
   background service on your machine):
   ```
   ollama serve
   ```

5. **Open a terminal in the `DBMS-BOT` folder** and install the Python
   dependency:
   ```
   py -3 -m pip install -r requirements.txt
   ```

   > If `python`/`pip` on your system resolves to an unrelated environment
   > (e.g. a venv with no `pip`), use the `py` launcher as shown above —
   > it reliably finds your real Python install on Windows. The included
   > `.bat` files already call `py -3` / `pyw -3` for this reason.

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
- Keep going — you can ask as many questions as you want in the same
  session.
- Type `exit` (and press Enter) to quit.

### Background Mode

Double-click **`Background.bat`**.

- It starts `dbms_bot.py` in `background` mode with **no visible console
  window**, as a single continuous process, and writes its process ID to
  `bot.pid`.
- From then on, just copy a DBMS question (with schema/sample output if
  relevant) anywhere on your system — the bot detects it, generates the
  SQL, and **replaces your clipboard contents** with the SQL automatically.
- It polls the clipboard roughly once per second and ignores:
  - text that doesn't look like a DBMS question,
  - SQL it just generated (so it never reprocesses its own output),
  - running a second instance while one is already active (it checks for
    `bot.pid` first).
- Running `Background.bat` again while a bot is already running will warn
  you to stop it first instead of starting a duplicate.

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
