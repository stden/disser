"""Статический снимок не должен превращаться в вымышленный результат тестов."""

from dataclasses import FrozenInstanceError

import pytest

from tools.thesis_dsl.pilot import (
    PILOT,
    count_mcp_tools,
    count_scenario_definitions,
    source_digest,
)


def test_scenarios_are_definitions_not_example_executions():
    source = """Функционал: пример
  Сценарий: обычный
  Структура сценария: варианты
    Примеры:
      | x |
      | 1 |
      | 2 |
  # Сценарий: комментарий
  Scenario: English
"""
    assert count_scenario_definitions(source) == 3


def test_tools_are_counted_without_importing_or_executing_server():
    source = """raise RuntimeError('never execute')
@mcp.tool()
def first(): pass
@mcp.resource('x://y')
def resource(): pass
@mcp.tool
async def second(): pass
"""
    assert count_mcp_tools(source) == 2


def test_digest_covers_paths_and_contents(tmp_path):
    (tmp_path / "first").write_text("alpha")
    (tmp_path / "second").write_text("beta")
    before = source_digest(tmp_path, ("first", "second"))
    (tmp_path / "second").write_text("changed")
    assert source_digest(tmp_path, ("first", "second")) != before
    assert source_digest(tmp_path, ("second", "first")) != before


def test_snapshot_records_verified_scale_and_limits():
    assert PILOT.metric("specifications").count == 49
    assert PILOT.metric("skills").count == 31
    assert PILOT.metric("mcp_tools").count == 12
    assert PILOT.metric("scenario_definitions").count == 1127
    assert PILOT.metric("diagrams_svg").count == 8
    assert all(metric.source_paths and len(metric.source_sha256) == 64
               for metric in PILOT.metrics)
    assert any("успешное прохождение" in item for item in PILOT.limitations)
    with pytest.raises(FrozenInstanceError):
        PILOT.checked_on = "changed"
