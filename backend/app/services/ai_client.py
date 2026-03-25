"""
Provider-agnostic LLM completion client.

Controlled by environment variables:
  AI_PROVIDER=anthropic   (default) → uses ANTHROPIC_API_KEY
  AI_PROVIDER=openai               → uses OPENAI_API_KEY

Model mapping:
  model_hint="smart" → claude-sonnet-4-6  /  gpt-4o
  model_hint="fast"  → claude-haiku-4-5-20251001  /  gpt-4o-mini
"""
import logging
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)

_MODELS = {
    "anthropic": {
        "smart": "claude-sonnet-4-6",
        "fast":  "claude-haiku-4-5-20251001",
    },
    "openai": {
        "smart": "gpt-4o",
        "fast":  "gpt-4o-mini",
    },
}


def _provider() -> str:
    return (settings.AI_PROVIDER or "anthropic").lower()


def has_api_key() -> bool:
    """Return True if the configured provider has an API key set."""
    p = _provider()
    if p == "openai":
        return bool(settings.OPENAI_API_KEY)
    return bool(settings.ANTHROPIC_API_KEY)


def complete(
    user_prompt: str,
    system_prompt: str = "",
    model_hint: str = "smart",
    max_tokens: int = 8192,
) -> str:
    """
    Call the configured LLM provider and return the text response.

    Args:
        user_prompt:   The user-turn message.
        system_prompt: Optional system-level instructions (ignored for providers
                       that don't support system prompts natively — OpenAI handles
                       it as a leading system message).
        model_hint:    "smart" or "fast".
        max_tokens:    Maximum tokens in the response.

    Returns:
        Plain text response from the model.

    Raises:
        RuntimeError: If no API key is configured for the selected provider.
    """
    p = _provider()
    if p == "openai":
        return _complete_openai(system_prompt, user_prompt, model_hint, max_tokens)
    return _complete_anthropic(system_prompt, user_prompt, model_hint, max_tokens)


def _complete_anthropic(
    system_prompt: str,
    user_prompt: str,
    model_hint: str,
    max_tokens: int,
) -> str:
    if not settings.ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not configured")

    import anthropic as _anthropic

    model = _MODELS["anthropic"].get(model_hint, _MODELS["anthropic"]["smart"])
    logger.info("ai_client: calling Anthropic model=%s", model)

    client = _anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    kwargs = dict(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": user_prompt}],
    )
    if system_prompt:
        kwargs["system"] = system_prompt

    message = client.messages.create(**kwargs)
    return message.content[0].text


def _complete_openai(
    system_prompt: str,
    user_prompt: str,
    model_hint: str,
    max_tokens: int,
) -> str:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not configured")

    from openai import OpenAI

    model = _MODELS["openai"].get(model_hint, _MODELS["openai"]["smart"])
    logger.info("ai_client: calling OpenAI model=%s", model)

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})

    client = OpenAI(api_key=settings.OPENAI_API_KEY)
    completion = client.chat.completions.create(
        model=model,
        max_tokens=max_tokens,
        messages=messages,
    )
    return completion.choices[0].message.content
