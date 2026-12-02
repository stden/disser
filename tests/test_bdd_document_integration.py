"""Регрессии интеграции реестра с Python-проекциями и реальным Typst."""

from pathlib import Path

import pytest

from bdd import document
from bdd.inventory import document_sources


def test_walker_follows_local_imports_and_python_figure_registry(tmp_path):
    (tmp_path / "generated/figures/dissertation").mkdir(parents=True)
    (tmp_path / "tools/thesis_dsl").mkdir(parents=True)
    (tmp_path / "generated/figures/dissertation/model-m.svg").write_text("<svg/>")
    for name in ("illustrations.py", "illustrations_data.py"):
        (tmp_path / "tools/thesis_dsl" / name).write_text("# declaration")
    (tmp_path / "helpers.typ").write_text("#let identity(x) = x")
    (tmp_path / "main.typ").write_text('#import "helpers.typ": identity\n#image("generated/figures/dissertation/model-m.svg")')
    sources = {path.relative_to(tmp_path).as_posix() for path in document_sources(tmp_path, ("main.typ",))}
    assert sources == {"main.typ", "helpers.typ", "tools/thesis_dsl/illustrations.py", "tools/thesis_dsl/illustrations_data.py"}


def test_repeated_include_does_not_require_equal_static_and_rendered_counts(tmp_path):
    (tmp_path / "shared.typ").write_text("$x = 1$")
    (tmp_path / "main.typ").write_text('#include "shared.typ"\n#include "shared.typ"')
    audit = document.math_render_audit(tmp_path, "main.typ")
    assert audit["authored_occurrences"] == 1
    assert audit["rendered_occurrences"] == 2
    assert audit["missing"] == []


def test_hidden_equation_is_detected_by_independent_render_query(tmp_path):
    (tmp_path / "main.typ").write_text("$x = 1$\n#if false [$x = 1$]")
    audit = document.math_render_audit(tmp_path, "main.typ")
    assert audit["rendered_occurrences"] == 1
    assert audit["missing"][0]["count"] == 1
    assert "x = 1" in audit["missing"][0]["expressions"]


def test_unknown_math_macro_requires_an_explicit_dynamic_contract(tmp_path):
    (tmp_path / "main.typ").write_text("#let unsupported = 1\n$x = #unsupported$")
    with pytest.raises(ValueError, match="динамическ"):
        document.math_render_audit(tmp_path, "main.typ")


def test_loyalty_macro_is_compared_with_python_domain_data(tmp_path):
    (tmp_path / "main.typ").write_text("#let base-rule = (threshold: 20000)\n$T = #base-rule.threshold$")
    audit = document.math_render_audit(tmp_path, "main.typ")
    assert audit["dynamic_contracts"][0]["family"] == "loyalty"
    assert audit["missing"][0]["count"] == 1
