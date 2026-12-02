"""Типизированная проекция существующей спецификации трассировки."""

import json
from pathlib import Path

from .models import TraceEdge, TraceGraph, TraceNode
from .passport import PASSPORT


# Редакционная связь задач с главами, не доказательство содержательной полноты.
TASK_CHAPTERS = (
    ("task.1", "chapter.1"), ("task.2", "chapter.2"),
    ("task.3", "chapter.3"), ("task.4", "chapter.3"), ("task.5", "chapter.4"),
)
RESULT_NOVELTY = {
    "result.model": "novelty.1", "result.method": "novelty.2",
    "result.synthesis": "novelty.3", "result.platform": "novelty.4",
}


def _source_identifier(identifier):
    if identifier.startswith("document.chapter"):
        return "chapter." + identifier.removeprefix("document.chapter")
    return "source:" + identifier


def _source_nodes(sources):
    nodes = {}
    for identifier, source in sources.items():
        kind, label = "source", identifier
        if identifier.startswith("document.chapter"):
            kind, label = "chapter", "Глава " + identifier.removeprefix("document.chapter")
        elif identifier == "document.conclusion":
            kind, label = "conclusion", "Заключение"
        key = _source_identifier(identifier)
        nodes[key] = TraceNode(key, kind, label, (source["path"],))
    return nodes


def _passport_labels(model_nodes):
    labels = {item.id: item.text for item in (PASSPORT.goal, *PASSPORT.tasks, *PASSPORT.positions)}
    results = {node["id"] for node in model_nodes if node["kind"] == "result"}
    if results != RESULT_NOVELTY.keys():
        raise ValueError("Идентификаторы результатов не совпадают с привязками новизны")
    novelty = {item.id: item.text for item in PASSPORT.novelty}
    labels.update({identifier: novelty[novelty_id] for identifier, novelty_id in RESULT_NOVELTY.items()})
    return labels


def _reference_edges(records):
    edges = set()
    for record in records:
        for field, value in record.items():
            if not field.endswith(("_ref", "_refs")):
                continue
            kind = field.removesuffix("s").removesuffix("_ref")
            for target in value if isinstance(value, list) else [value]:
                target_id = _source_identifier(target) if kind == "source" else target
                edges.add(TraceEdge(record["id"], target_id, kind))
    return edges


def _chapter_edges(nodes):
    edges = set()
    chapter_sources = {node.sources[0]: node.id for node in nodes.values() if node.kind == "chapter"}
    for node in nodes.values():
        for source in node.sources:
            parts = Path(source).parts
            if len(parts) < 4 or not parts[2].startswith("section"):
                continue
            wrapper = str(Path(*parts[:2]) / (parts[2] + ".typ"))
            if wrapper in chapter_sources:
                edges.add(TraceEdge(node.id, chapter_sources[wrapper], "chapter"))
    return edges


def load_trace_graph(root: Path) -> TraceGraph:
    model = json.loads((Path(root) / "specs/dissertation/model.json").read_text(encoding="utf-8"))
    nodes = _source_nodes(model["sources"])
    labels = _passport_labels(model["nodes"])
    for record in model["nodes"]:
        identifier = record["id"]
        if identifier in nodes:
            raise ValueError(f"Повторный идентификатор трассировки: {identifier}")
        sources = tuple(model["sources"][source]["path"] for source in record.get("source_refs", ()))
        nodes[identifier] = TraceNode(identifier, record["kind"], labels.get(identifier, record["title"]),
                                      sources, record.get("status"))
    for metric in model["metrics"]:
        identifier = metric["id"]
        if identifier in nodes:
            raise ValueError(f"Повторный идентификатор трассировки: {identifier}")
        source = model["sources"][metric["source_ref"]]["path"]
        nodes[identifier] = TraceNode(identifier, "metric", metric["title"], (source,))
    edges = _reference_edges([*model["nodes"], *model["metrics"]]) | _chapter_edges(nodes)
    edges.update(TraceEdge(task, chapter, "chapter") for task, chapter in TASK_CHAPTERS)
    for edge in edges:
        if edge.source not in nodes or edge.target not in nodes:
            raise ValueError(f"Неизвестная ссылка трассировки: {edge.source} → {edge.target}")
    return TraceGraph(tuple(nodes[key] for key in sorted(nodes)),
                      tuple(sorted(edges, key=lambda edge: (edge.source, edge.kind, edge.target))))
