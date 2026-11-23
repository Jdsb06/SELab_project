from pathlib import Path

import pytest

from tools.check_docs import main


def test_document_links_and_render(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "design.md").write_text("# Design\n")
    (tmp_path / "README.md").write_text("[Design](docs/design.md) [Web](https://example.com)\n")
    assert main() == 0
    assert (tmp_path / "dist/docs/docs/design.html").read_text() == "<h1>Design</h1>\n"
    (tmp_path / "docs/design.md").unlink()
    assert main() == 1
