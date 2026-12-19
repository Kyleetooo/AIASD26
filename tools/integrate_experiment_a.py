from pathlib import Path

def read(p):
    return Path(p).read_text(encoding="utf-8").replace("\r\n", "\n")

def write(p, s):
    Path(p).write_text(s, encoding="utf-8", newline="\n")

# 1) ranking.py = Experiment A solution, only the local RankedPath replaced by the project's model
raw = read("experiments/A/raw/solution.py")
start = raw.index("@dataclass(frozen=True)\nclass RankedPath:")
end = raw.index("def _validate_k")
code = raw[:start] + raw[end:]
assert "from dataclasses import dataclass, field\n" in code
code = code.replace("from dataclasses import dataclass, field\n", "")
assert "import networkx as nx\n" in code
code = code.replace("import networkx as nx\n", "import networkx as nx\n\nfrom adpathrank.models import RankedPath\n", 1)
header = ("# Integrated from experiments/A/raw/solution.py (Experiment A, AI-generated, first response).\n"
          "# Only change: the local RankedPath dataclass was removed in favour of adpathrank.models.RankedPath.\n")
write("src/adpathrank/ranking.py", header + code)

# 2) engine.py: replace the stub by the integrated implementation
eng = read("src/adpathrank/engine.py")
s = eng.index("def rank_paths(")
e = eng.index("def _to_path(")
eng = eng[:s] + eng[e:]
old_imp = "from adpathrank.models import Path, RankedPath\n"
assert old_imp in eng
eng = eng.replace(old_imp, "from adpathrank.models import Path\nfrom adpathrank.ranking import rank_paths  # noqa: F401  (integrated from Experiment A)\n")
old_doc = "Experimental mode (NOT implemented in the initial prototype): ``rank_paths``."
assert old_doc in eng
eng = eng.replace(old_doc, "Experimental mode (integrated after the A/B experiment, see ranking.py): ``rank_paths``.")
write("src/adpathrank/engine.py", eng)

# 3) CLI test: ranked mode now works
t = read("tests/unit/test_cli.py")
old_t = 'def test_cli_ranked_not_implemented_yet(tmp_path):\n    assert main([graph_file(tmp_path), "--mode", "ranked"]) == 3\n'
assert old_t in t
new_t = ('def test_cli_ranked_mode(tmp_path, capsys):\n'
         '    assert main([graph_file(tmp_path), "--mode", "ranked", "-k", "3"]) == 0\n'
         '    out = capsys.readouterr().out\n'
         '    assert out.startswith("1. u1 -[MemberOf]-> g1") and "score=4" in out\n')
write("tests/unit/test_cli.py", t.replace(old_t, new_t))

# 4) README status line
r = read("README.md")
old_r = "`shortest_paths` implemented; `rank_paths` **intentionally unimplemented** until the experiment"
if old_r in r:
    write("README.md", r.replace(old_r, "`shortest_paths` and `rank_paths` implemented (`rank_paths` integrated from Experiment A)"))
print("integration patch applied")
