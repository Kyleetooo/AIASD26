"""Component 3 - Reporting: render paths as text or JSON."""

from __future__ import annotations

import json
from typing import Sequence

from adpathrank.models import Path


def format_paths(paths: Sequence[Path]) -> str:
    """Human-readable, numbered list of paths."""
    if not paths:
        return "No attack paths found."
    lines = []
    for index, path in enumerate(paths, start=1):
        parts = [path.nodes[0]]
        for edge_type, node in zip(path.edges, path.nodes[1:]):
            parts.append(f"-[{edge_type}]-> {node}")
        score = getattr(path, "score", None)
        suffix = f"  (score={score:g})" if score is not None else f"  (edges={len(path.edges)})"
        lines.append(f"{index}. " + " ".join(parts) + suffix)
    return "\n".join(lines)


def paths_to_json(paths: Sequence[Path]) -> str:
    """Machine-readable JSON array."""
    items = []
    for path in paths:
        item = {"nodes": list(path.nodes), "edges": list(path.edges)}
        score = getattr(path, "score", None)
        if score is not None:
            item["score"] = score
        items.append(item)
    return json.dumps(items, indent=2)
