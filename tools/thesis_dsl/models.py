"""Типизированные данные предметного контура диссертации."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextItem:
    id: str
    text: str
    source: str


@dataclass(frozen=True)
class ResearchPassport:
    goal: TextItem
    tasks: tuple[TextItem, ...]
    novelty: tuple[TextItem, ...]
    positions: tuple[TextItem, ...]
    goal_prefix: str
    goal_suffix: str
    novelty_heading: str
    positions_heading: str


@dataclass(frozen=True)
class Metadata:
    title: str
    author: str
    author_short: str
    speciality_code: str
    speciality_name: str
    degree: str
    ministry: str
    organization: str
    organization_loc: str
    city: str
    year: str
    supervisor_role: str
    supervisor_regalia: str
    supervisor_degree: str
    supervisor_position: str
    supervisor_name: str
    council: str | None = None
    council_org: str | None = None
    defense_date: str | None = None
    defense_address: str | None = None
    opponents: tuple[str, ...] = ()
    leading_org: str | None = None
    website: str | None = None
    mailing_date: str | None = None
    secretary: str | None = None


@dataclass(frozen=True)
class LoyaltyRule:
    threshold: int
    base_rate: int = 100
    high_rate: int = 200
    denominator: int = 10000


@dataclass(frozen=True)
class BoundaryRow:
    amount: int
    expected: int


@dataclass(frozen=True)
class TraceNode:
    id: str
    kind: str
    label: str
    sources: tuple[str, ...] = ()
    status: str | None = None


@dataclass(frozen=True)
class TraceEdge:
    source: str
    target: str
    kind: str


@dataclass(frozen=True)
class TraceGraph:
    nodes: tuple[TraceNode, ...]
    edges: tuple[TraceEdge, ...]

    def node_by_id(self, identifier: str) -> TraceNode:
        for node in self.nodes:
            if node.id == identifier:
                return node
        raise KeyError(identifier)
