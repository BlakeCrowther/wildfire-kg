"""Offline smoke tests for the LangGraph API: what langgraph.json deploys must import and build."""

import importlib
import json
import shutil
from pathlib import Path

import pytest
from wildfire_kg_api.orchestration.agent import create_wildfire_react_agent
from wildfire_kg_api.orchestration.prompts import (
    list_prompts,
    prompt_registry,
    refresh_prompts,
)

API_DIR = Path(__file__).resolve().parents[1] / "applications" / "wildfire-kg-api"
LANGGRAPH_CONFIG = json.loads((API_DIR / "langgraph.json").read_text())


@pytest.mark.parametrize(
    "entry_point",
    [*LANGGRAPH_CONFIG["graphs"].values(), LANGGRAPH_CONFIG["http"]["app"]],
)
def test_langgraph_entry_point_resolves(entry_point: str) -> None:
    module_name, attribute = entry_point.split(":")
    assert hasattr(importlib.import_module(module_name), attribute)


def test_every_prompt_file_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The registry logs and skips a prompt file it can't parse, so a broken one only
    # surfaces when a tool asks for it. Load a copy from under a dot-directory, as in
    # a .claude/worktrees/ checkout.
    prompts_dir = tmp_path / ".checkout" / "prompts"
    shutil.copytree(
        prompt_registry._prompts_dir, prompts_dir, ignore=shutil.ignore_patterns(".*")
    )
    # Both patches undo themselves after the test, restoring the shared registry.
    monkeypatch.setattr(prompt_registry, "_prompts_dir", prompts_dir)
    monkeypatch.setattr(prompt_registry, "_prompts", {})
    refresh_prompts()
    assert len(list_prompts()) == len(list(prompts_dir.rglob("*.yaml")))


def test_agent_graph_builds_offline(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-a-real-key")
    graph = create_wildfire_react_agent()
    assert {"agent", "tools"} <= set(graph.get_graph().nodes)
