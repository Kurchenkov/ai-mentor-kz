"""Interactive console loop for the Kazakh language AI mentor."""

import json
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from mentor.config import OPENAI_API_KEY, OPENAI_MODEL, load_system_prompt
from mentor.llm import chat, make_client

console = Console()

HELP_TEXT = """\
Доступные команды:
  /help     — показать эту справку
  /reset    — начать новую сессию (очистить историю)
  /save     — сохранить историю в файл history_<timestamp>.json
  /history  — показать количество сообщений в текущей сессии
  /exit     — выйти (Ctrl+C тоже работает)

Просто пишите сообщение — ментор ответит.
"""


def banner() -> None:
    console.print(
        Panel.fit(
            "[bold cyan]ИИ-ментор по казахскому языку[/bold cyan]\n"
            f"Модель: [yellow]{OPENAI_MODEL}[/yellow]\n"
            "Введите [green]/help[/green] для справки или [green]/exit[/green] для выхода.",
            border_style="cyan",
        )
    )


def save_history(messages: list[dict]) -> Path:
    """Dump the full conversation (including system prompt) to a JSON file."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = Path(f"history_{timestamp}.json")
    path.write_text(json.dumps(messages, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def run() -> None:
    if not OPENAI_API_KEY:
        console.print(
            "[red]Ошибка:[/red] переменная OPENAI_API_KEY не задана. "
            "Скопируйте .env.example в .env и впишите ключ."
        )
        return

    banner()
    client = make_client()
    system_message = {"role": "system", "content": load_system_prompt()}
    messages: list[dict] = [system_message]

    while True:
        try:
            user_input = Prompt.ask("[bold green]Вы[/bold green]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Сау болыңыз! До встречи.[/dim]")
            return

        if not user_input:
            continue

        if user_input.startswith("/"):
            if user_input in ("/exit", "/quit"):
                console.print("[dim]Сау болыңыз! До встречи.[/dim]")
                return
            if user_input == "/help":
                console.print(HELP_TEXT)
                continue
            if user_input == "/reset":
                messages = [system_message]
                console.print("[yellow]История очищена. Новая сессия.[/yellow]")
                continue
            if user_input == "/save":
                path = save_history(messages)
                console.print(f"[green]История сохранена:[/green] {path}")
                continue
            if user_input == "/history":
                # exclude the system message from the count
                console.print(f"[cyan]Сообщений в сессии: {len(messages) - 1}[/cyan]")
                continue
            console.print(f"[red]Неизвестная команда:[/red] {user_input}. Введите /help.")
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            with console.status("[dim]Ментор думает...[/dim]", spinner="dots"):
                reply = chat(client, messages)
        except Exception as e:
            console.print(f"[red]Ошибка обращения к LLM:[/red] {e}")
            messages.pop()
            continue

        messages.append({"role": "assistant", "content": reply})
        console.print(Panel(Markdown(reply), title="[bold magenta]Ментор[/bold magenta]", border_style="magenta"))


if __name__ == "__main__":
    run()
