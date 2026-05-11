# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Console AI mentor for learning Kazakh. The user-facing language is Russian (prompts, banner, slash-command help text); the teaching target is Kazakh. Preserve both languages when editing UI strings.

## Common commands

Preferred (uv handles venv + deps automatically):

```bash
uv run python main.py
```

Pip-based alternative:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on Unix: source .venv/bin/activate
pip install -e .
python main.py
```

Configuration is loaded from `.env` at the project root (copy from `.env.example`). Required: `OPENAI_API_KEY`. Optional with defaults: `OPENAI_API_URL` (`https://api.openai.com/v1`), `OPENAI_MODEL` (`gpt-4o-mini`). Any OpenAI-compatible endpoint works (DeepSeek, Groq, Ollama, etc.) — see README for URL/model pairs.

There are no tests, linters, or build steps configured.

## Architecture

Three-module package under `mentor/` plus a thin entry point:

- `mentor/config.py` — loads `.env` via `python-dotenv` at import time, resolves `BASE_DIR` from `__file__`, and exposes `load_system_prompt()` which reads `system_prompt.txt` from the project root. Because env vars are read at module import, changing `.env` requires restarting the process.
- `mentor/llm.py` — wraps `openai.OpenAI`. `make_client()` constructs the client against `OPENAI_API_URL`; `chat()` is a stateless call that sends the full `messages` list and returns the assistant string. Conversation state lives in the caller, not here.
- `mentor/cli.py` — owns the REPL. Holds the `messages: list[dict]` array, prepending a single system message built from `system_prompt.txt`. Slash commands (`/help`, `/reset`, `/save`, `/history`, `/exit`/`/quit`) are intercepted before any LLM call. On LLM errors the last user message is popped so the history stays consistent for retry. UI uses `rich` (Panel + Markdown rendering for assistant replies, status spinner during requests).
- `main.py` — imports and calls `mentor.cli.run`.

Mentor persona, teaching style, and topic boundaries are entirely defined by `system_prompt.txt` (not by code). Behavioral changes to the mentor should usually edit that file rather than the Python modules.

`/save` writes `history_<timestamp>.json` to the current working directory and includes the system message in the dump.
