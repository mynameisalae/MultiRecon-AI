from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


ModelProfile = Literal["test", "prod"]


@dataclass(frozen=True)
class ModelSelection:
    orchestrator: str
    osint: str
    dns: str
    scanner: str
    correlator: str
    reporter: str
    fallback: str


TEST_MODELS = ModelSelection(
    orchestrator="meta-llama/llama-4-maverick:free",
    osint="meta-llama/llama-4-scout:free",
    dns="meta-llama/llama-4-scout:free",
    scanner="qwen/qwen3-235b-a22b:free",
    correlator="deepseek/deepseek-r1-zero:free",
    reporter="google/gemini-2.5-pro-exp-03-25:free",
    fallback="openrouter/free",
)

PROD_MODELS = ModelSelection(
    orchestrator="anthropic/claude-sonnet-4.5",
    osint="google/gemini-2.5-pro",
    dns="deepseek/deepseek-r1",
    scanner="anthropic/claude-sonnet-4.5",
    correlator="anthropic/claude-opus-4",
    reporter="google/gemini-2.5-pro",
    fallback="anthropic/claude-sonnet-4.5",
)


def get_model_id(agent: str, profile: ModelProfile = "test") -> str:
    selection = TEST_MODELS if profile == "test" else PROD_MODELS
    return getattr(selection, agent, selection.fallback)
