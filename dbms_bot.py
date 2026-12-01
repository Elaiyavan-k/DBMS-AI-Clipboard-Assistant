"""
DBMS AI Clipboard Assistant
Core logic shared by Terminal Mode and Background Mode.

- Sends a DBMS question to a local Ollama model (qwen2.5-coder:7b)
- Gets back ONLY a SQL query (no prose, no markdown, no code fences)
- Copies that SQL to the clipboard

Usage:
    python dbms_bot.py terminal      -> interactive terminal mode
    python dbms_bot.py background    -> silent clipboard-watcher mode
"""

import sys
import time
import re
import json
import urllib.request
import urllib.error

import pyperclip

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "qwen2.5-coder:7b"
POLL_INTERVAL = 1.0  # seconds, background mode clipboard poll rate

SYSTEM_PROMPT = (
    "You are an expert SQL and DBMS assistant. You write SQLite-compatible SQL.\n"
    "Rules:\n"
    "- Carefully read any table names, column names, schemas, or sample outputs given.\n"
    "- Never invent a column or table that is not present in the question.\n"
    "- Correctly handle joins, nested/sub-queries, aggregate functions, GROUP BY, "
    "HAVING, ORDER BY, and set operations as needed.\n"
    "- Return ONLY the final executable SQL query.\n"
    "- Do NOT include explanations, comments, markdown, or code fences (no ```).\n"
    "- Output must be plain SQL text only, ending with a semicolon."
)


def clean_sql(text: str) -> str:
    """Strip markdown fences / stray prose the model might still add."""
    text = text.strip()
    # Remove ```sql ... ``` or ``` ... ``` fences
    text = re.sub(r"^```(?:sql)?\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"```$", "", text).strip()
    # If the model added a leading label like "SQL:" strip it
    text = re.sub(r"^(sql|query|answer)\s*:\s*", "", text, flags=re.IGNORECASE)
    return text.strip()


def ask_ollama(question: str) -> str:
    """Send the question to the local Ollama API and return cleaned SQL."""
    payload = {
        "model": MODEL,
        "prompt": question,
        "system": SYSTEM_PROMPT,
        "stream": False,
        "options": {"temperature": 0},
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=data, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            return clean_sql(body.get("response", ""))
    except urllib.error.URLError as e:
        raise ConnectionError(
            f"Could not reach Ollama at {OLLAMA_URL}. "
            f"Is 'ollama serve' running and is the model pulled? ({e})"
        )


def is_probable_dbms_question(text: str) -> bool:
    """Heuristic filter so background mode doesn't react to random clipboard text."""
    if not text or len(text.strip()) < 8:
        return False
    keywords = (
        "select", "table", "schema", "query", "sql", "column", "database",
        "join", "where", "group by", "order by", "insert", "update", "delete",
        "create table", "primary key", "foreign key", "find", "list", "retrieve",
        "display", "write a query", "output",
    )
    lower = text.lower()
    return any(k in lower for k in keywords)


def looks_like_sql(text: str) -> bool:
    """Used to avoid re-processing SQL the bot itself just produced."""
    if not text:
        return False
    stripped = text.strip().upper()
    return stripped.startswith(
        ("SELECT", "INSERT", "UPDATE", "DELETE", "CREATE", "WITH", "ALTER", "DROP")
    )


def run_terminal_mode():
    print("=" * 60)
    print(" DBMS AI Clipboard Assistant - Terminal Mode")
    print(" Model:", MODEL)
    print(" Paste a DBMS question below. Type 'exit' to quit.")
    print("=" * 60)

    while True:
        print("\nEnter question (end with an empty line):")
        lines = []
        while True:
            try:
                line = input()
            except EOFError:
                return
            if line.strip().lower() == "exit":
                return
            if line == "" and lines:
                break
            if line == "" and not lines:
                continue
            lines.append(line)

        question = "\n".join(lines).strip()
        if not question:
            continue

        print("\nGenerating SQL...")
        try:
            sql = ask_ollama(question)
        except ConnectionError as e:
            print(f"[ERROR] {e}")
            continue

        if not sql:
            print("[ERROR] Model returned an empty response.")
            continue

        pyperclip.copy(sql)
        print("\n" + sql)
        print("\n[Copied to clipboard]")


def run_background_mode():
    print("DBMS AI Clipboard Assistant - Background Mode started.")
    print("Monitoring clipboard... (stop with Stop.bat)")

    last_seen = None
    last_generated = None

    try:
        last_seen = pyperclip.paste()
    except Exception:
        last_seen = None

    while True:
        try:
            current = pyperclip.paste()
        except Exception:
            time.sleep(POLL_INTERVAL)
            continue

        if current != last_seen:
            last_seen = current

            # Skip SQL we just generated ourselves (prevents reprocessing loop)
            if current == last_generated:
                time.sleep(POLL_INTERVAL)
                continue
            if looks_like_sql(current):
                time.sleep(POLL_INTERVAL)
                continue
            if not is_probable_dbms_question(current):
                time.sleep(POLL_INTERVAL)
                continue

            try:
                sql = ask_ollama(current)
            except ConnectionError:
                time.sleep(POLL_INTERVAL)
                continue

            if sql:
                pyperclip.copy(sql)
                last_generated = sql
                last_seen = sql  # so we don't immediately re-detect our own output

        time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    mode = sys.argv[1].lower() if len(sys.argv) > 1 else "terminal"
    if mode == "background":
        run_background_mode()
    else:
        run_terminal_mode()
