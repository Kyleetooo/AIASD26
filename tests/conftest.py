from pathlib import Path

import pytest

DEV_CASES = Path(__file__).parent / "dev" / "cases"


@pytest.fixture(scope="session")
def dev_cases_dir() -> Path:
    return DEV_CASES
