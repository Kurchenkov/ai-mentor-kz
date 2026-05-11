"""LLM client wrapper around an OpenAI-compatible chat completions API."""

from openai import OpenAI

from mentor.config import OPENAI_API_KEY, OPENAI_API_URL, OPENAI_MODEL


def make_client() -> OpenAI:
    """Build an OpenAI client pointed at the configured base URL."""
    return OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_API_URL)


def chat(client: OpenAI, messages: list[dict]) -> str:
    """Send the conversation to the model and return the assistant reply."""
    response = client.chat.completions.create(model=OPENAI_MODEL, messages=messages)
    return response.choices[0].message.content
