"""Общий контекст русскоязычных сценариев диссертации."""

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiment"))


def before_all(context):
    context.repo = ROOT
