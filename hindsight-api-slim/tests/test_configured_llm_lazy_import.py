import builtins
from unittest.mock import AsyncMock, MagicMock

import pytest

from hindsight_api.engine.llm_wrapper import ConfiguredLLMProvider


@pytest.mark.asyncio
async def test_non_gemini_calls_do_not_import_gemini_provider(monkeypatch):
    provider = MagicMock()
    provider.call = AsyncMock(return_value="call-result")
    provider.call_with_tools = AsyncMock(return_value="tools-result")
    configured = ConfiguredLLMProvider(provider, gemini_safety_settings=None)
    real_import = builtins.__import__

    def reject_gemini_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name.endswith("providers.gemini_llm"):
            raise AssertionError("non-Gemini LLM call imported the Gemini provider")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", reject_gemini_import)

    assert await configured.call(messages=[]) == "call-result"
    assert await configured.call_with_tools(messages=[], tools=[]) == "tools-result"
    provider.call.assert_awaited_once_with(messages=[])
    provider.call_with_tools.assert_awaited_once_with(messages=[], tools=[])
