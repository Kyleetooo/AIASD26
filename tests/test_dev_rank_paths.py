"""Development tests for rank_paths (DT-01 ... DT-06).

These tests are EXPERIMENTAL: they fail until rank_paths is implemented/integrated
(Week 2). Run only the prototype tests with:  pytest -m "not experimental"
"""

from pathlib import Path

import pytest

import casekit
from adpathrank.engine import rank_paths

CASES = casekit.load_cases(Path(__file__).parent / "dev" / "cases")


@pytest.mark.experimental
@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_dev_case(case):
    result = casekit.run_case(case, rank_paths)
    assert result["passed"], "; ".join(result["details"])
