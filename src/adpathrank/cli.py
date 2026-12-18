"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys

from adpathrank.engine import rank_paths, shortest_paths
from adpathrank.errors import GraphValidationError
from adpathrank.ingestion import load_graph
from adpathrank.models import DEFAULT_WEIGHTS
from adpathrank.reporting import format_paths, paths_to_json


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="adpathrank", description=__doc__)
    parser.add_argument("graph", help="path to the graph JSON file")
    parser.add_argument("--mode", choices=["shortest", "ranked"], default="shortest")
    parser.add_argument("--weights", help="JSON file with edge-type weights (ranked mode)")
    parser.add_argument("-k", type=int, default=5, help="number of paths (ranked mode)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        graph = load_graph(args.graph)
        if args.mode == "shortest":
            paths = shortest_paths(graph)
        else:
            weights = DEFAULT_WEIGHTS
            if args.weights:
                with open(args.weights, "r", encoding="utf-8") as handle:
                    weights = json.load(handle)
            paths = rank_paths(graph, weights, args.k)
    except GraphValidationError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    except NotImplementedError as exc:
        print(f"Not available: {exc}", file=sys.stderr)
        return 3
    except ValueError as exc:
        print(f"Invalid parameter: {exc}", file=sys.stderr)
        return 2
    print(paths_to_json(paths) if args.format == "json" else format_paths(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
