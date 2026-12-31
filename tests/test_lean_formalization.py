"""Tests for the Lean 4 formalization and its alignment with Section 3.6."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = ROOT / "lean"
DISSER_DIR = LEAN_DIR / "Disser"

EXPECTED_MODULES = (
    "Chapter1.lean",
    "Chapter2/Model.lean",
    "Chapter2/FOL.lean",
    "Chapter2/TraceAndImpact.lean",
    "Chapter2/AmbiguityAndPropagation.lean",
    "Chapter3/Loyalty.lean",
    "Chapter3/GenerateAndGuard.lean",
    "Chapter3/DSLReliability.lean",
    "Chapter3/LLMAlgorithms.lean",
    "Chapter4/EvaluationAndTrace.lean",
    "Errors.lean",
    "AxiomAudit.lean",
    "Tests.lean",
)

STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


def _strip_lean_comments(text: str) -> str:
    """Remove Lean block (`/- ... -/`) and line (`-- ...`) comments."""
    out: list[str] = []
    i = 0
    depth = 0
    n = len(text)
    while i < n:
        if depth == 0 and text.startswith("--", i):
            nl = text.find("\n", i)
            if nl == -1:
                break
            out.append("\n")
            i = nl + 1
        elif text.startswith("/-", i):
            depth += 1
            i += 2
        elif depth > 0 and text.startswith("-/", i):
            depth -= 1
            i += 2
        else:
            if depth == 0:
                out.append(text[i])
            elif text[i] == "\n":
                out.append("\n")
            i += 1
    return "".join(out)


def _find_lake() -> str | None:
    found = shutil.which("lake")
    if found:
        return found
    candidate = Path.home() / ".elan" / "bin" / "lake"
    if candidate.is_file():
        return str(candidate)
    return None


def test_expected_lean_modules_exist() -> None:
    missing = [rel for rel in EXPECTED_MODULES if not (DISSER_DIR / rel).is_file()]
    assert not missing, f"Missing Lean modules: {missing}"


def test_no_sorry_admit_or_custom_axioms() -> None:
    violations: list[str] = []
    for path in sorted(LEAN_DIR.rglob("*.lean")):
        if ".lake" in path.parts:
            continue
        code = _strip_lean_comments(path.read_text(encoding="utf-8"))
        for lineno, line in enumerate(code.splitlines(), 1):
            if re.search(r"\b(?:sorry|admit)\b", line):
                violations.append(f"{path.relative_to(ROOT)}:{lineno}: {line.strip()}")
            if re.match(r"^\s*(?:private\s+|protected\s+)?axiom\b", line):
                violations.append(f"{path.relative_to(ROOT)}:{lineno}: {line.strip()}")
    assert not violations, "Forbidden Lean constructs found:\n" + "\n".join(violations)


def test_section36_theorems_match_dsl_reliability_lean() -> None:
    typst_path = ROOT / "typst/parts/section3/06-dsl-reliability-lean.typ"
    lean_path = DISSER_DIR / "Chapter3/DSLReliability.lean"

    typst_text = typst_path.read_text(encoding="utf-8")
    lean_text = lean_path.read_text(encoding="utf-8")

    # Join Typst line breaks (`\` between adjacent backtick spans in table cells).
    normalized = re.sub(r"`\s*\\\s*`", "", typst_text)
    code_spans = re.findall(r"`([^`]+)`", normalized)
    cited: set[str] = set()
    for span in code_spans:
        joined = re.sub(r"\\\s*", "", span)
        for match in re.findall(r"\b(?:mechanism|boundary)\d+_[A-Za-z0-9_]+\b", joined):
            cited.add(match)

    declared = set(
        re.findall(r"^theorem\s+((?:mechanism|boundary)\d+_[A-Za-z0-9_]+)\b", lean_text, re.M)
    )

    assert len(declared) == 11
    assert cited == declared, f"Mismatch: only_in_typst={cited - declared}, only_in_lean={declared - cited}"


def test_llm_algorithms_lean_theorems_declared() -> None:
    llm_path = DISSER_DIR / "Chapter3/LLMAlgorithms.lean"
    text = llm_path.read_text(encoding="utf-8")
    required = {
        "bpe_roundtrip_fresh",
        "causal_attention_no_future_leak",
        "kvCache_exact_equivalence",
        "scoreToWeight_pos",
        "scoreToWeight_mono",
        "argmaxIdx_maximizes",
        "topKFilter_length_le",
        "constrainedArgmax_sound",
        "autoregressiveGenerate_length_bound",
        "ntpPairs_length",
        "grad_accumulation_equiv",
        "backprop_chain_rule_exact",
        "gdStepHalf_monotone",
        "sft_prompt_loss_invariant",
        "lora_zero_init_preserves_base",
        "lora_param_compression",
        "dpoMargin_monotone_chosen",
        "dpoMargin_antitone_rejected",
        "grpo_advantages_zero_sum",
        "rlvr_dsl_reward_sound",
    }
    declared = set(re.findall(r"^theorem\s+([A-Za-z0-9_]+)\b", text, re.M))
    missing = required - declared
    assert not missing, f"Missing LLM algorithm theorems: {sorted(missing)}"


def test_lean_tests_and_axiom_audit() -> None:
    lake = _find_lake()
    if lake is None:
        pytest.skip("lake is not installed in this environment")
        return

    env = dict(os.environ)
    env["PATH"] = f"{Path(lake).parent}:{env.get('PATH', '')}"

    tests_proc = subprocess.run(
        [lake, "env", "lean", "Disser/Tests.lean"],
        cwd=LEAN_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert tests_proc.returncode == 0, f"Disser/Tests.lean failed:\n{tests_proc.stdout}\n{tests_proc.stderr}"

    audit_proc = subprocess.run(
        [lake, "env", "lean", "Disser/AxiomAudit.lean"],
        cwd=LEAN_DIR,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert audit_proc.returncode == 0, f"Disser/AxiomAudit.lean failed:\n{audit_proc.stdout}\n{audit_proc.stderr}"

    output = audit_proc.stdout
    assert "sorryAx" not in output
    assert "depends on axioms:" in output
    for line in output.splitlines():
        if "depends on axioms: [" in line:
            inner = line.split("[", 1)[1].split("]", 1)[0]
            axioms = {item.strip() for item in inner.split(",") if item.strip()}
            unexpected = axioms - STANDARD_AXIOMS
            assert not unexpected, f"Unexpected axioms in line {line!r}: {unexpected}"
