"""Smoke tests for the CLI (component 3 wiring)."""

import json
from pathlib import Path

from adpathrank.cli import main

DT01 = Path(__file__).resolve().parents[1] / "dev" / "cases" / "DT-01.json"


def graph_file(tmp_path):
    path = tmp_path / "g.json"
    path.write_text(json.dumps(json.loads(DT01.read_text(encoding="utf-8"))["graph"]), encoding="utf-8")
    return str(path)


def test_cli_shortest_text(tmp_path, capsys):
    assert main([graph_file(tmp_path)]) == 0
    assert "u1 -[GenericAll]-> DC01" in capsys.readouterr().out


def test_cli_shortest_json(tmp_path, capsys):
    assert main([graph_file(tmp_path), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["nodes"] == ["u1", "DC01"]


def test_cli_invalid_input_exit_code(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{", encoding="utf-8")
    assert main([str(bad)]) == 2


def test_cli_ranked_mode(tmp_path, capsys):
    assert main([graph_file(tmp_path), "--mode", "ranked", "-k", "3"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("1. u1 -[MemberOf]-> g1") and "score=4" in out
