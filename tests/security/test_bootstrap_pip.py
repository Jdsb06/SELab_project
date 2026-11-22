from importlib.metadata import version
from pathlib import Path

from packaging.requirements import Requirement

BOOTSTRAP_REQUIREMENTS = Path(__file__).resolve().parents[2] / "requirements-bootstrap.txt"


def test_installed_pip_meets_bootstrap_requirement() -> None:
    requirement = Requirement(BOOTSTRAP_REQUIREMENTS.read_text(encoding="utf-8").strip())
    installed = version(requirement.name)
    assert installed in requirement.specifier, f"{installed} does not satisfy {requirement}"
