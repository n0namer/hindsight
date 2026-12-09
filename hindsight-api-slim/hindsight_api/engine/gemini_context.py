"""Lightweight request-scoped context shared by the LLM wrapper and Gemini provider."""

from contextvars import ContextVar

_safety_settings_ctx: ContextVar[list | None] = ContextVar("gemini_safety_settings", default=None)
