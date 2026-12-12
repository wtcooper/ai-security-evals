"""Token counting without tiktoken's download, for keyless smoke tests on air-gapped hosts.

Inspect estimates tokens with tiktoken's o200k_base encoding, which tiktoken downloads on
first use. Where that host is blocked, `mockllm` runs fail before any sample. Call `enable()`
in a test or smoke script (never in a real run) to count tokens as characters / 4 instead.
"""
from __future__ import annotations


def enable() -> None:
    from inspect_ai.model import _model, _tokens

    def approx(text: str) -> int:
        return max(1, len(text) // 4)

    async def count_text_tokens(self, text: str) -> int:
        return approx(text)

    _tokens.count_text_tokens = approx
    _model.count_text_tokens = approx
    _model.ModelAPI.count_text_tokens = count_text_tokens
