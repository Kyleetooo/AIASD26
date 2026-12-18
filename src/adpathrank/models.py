"""Shared constants and data structures."""

from __future__ import annotations

from dataclasses import dataclass

NODE_TYPES: tuple[str, ...] = ("User", "Group", "Computer")

EDGE_TYPES: tuple[str, ...] = (
    "MemberOf",
    "AdminTo",
    "HasSession",
    "CanRDP",
    "GenericAll",
    "ForceChangePassword",
)

# Illustrative weights used for tests and demos only. They are NOT calibrated
# against real attack techniques; calibration is a task of the thesis.
# Lower weight = easier / quieter edge = more attractive for the attacker.
DEFAULT_WEIGHTS: dict[str, float] = {
    "MemberOf": 1.0,
    "AdminTo": 2.0,
    "HasSession": 3.0,
    "CanRDP": 3.0,
    "GenericAll": 4.0,
    "ForceChangePassword": 2.0,
}


@dataclass
class Path:
    """A path through the graph.

    nodes: node ids in traversal order (length n + 1 for n edges)
    edges: edge types in traversal order (length n)
    """

    nodes: list[str]
    edges: list[str]


@dataclass
class RankedPath(Path):
    """A path together with its priority score (lower score = higher priority)."""

    score: float = 0.0
