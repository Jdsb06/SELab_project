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


def test_rendered_pages_link_to_other_html_pages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "script.py").touch()
    (tmp_path / "README.md").write_text(
        "[Guide][guide]\n\n[guide]: docs/guide.md#setup\n",
        encoding="utf-8",
    )
    (tmp_path / "docs/guide.md").write_text(
        "[Home](../README.md) [Code](../script.py) [Upstream](https://example.com/guide.md)\n",
        encoding="utf-8",
    )

    assert main() == 0
    assert 'href="docs/guide.html#setup"' in (tmp_path / "dist/docs/README.html").read_text()
    guide = (tmp_path / "dist/docs/docs/guide.html").read_text()
    assert 'href="../README.html"' in guide
    assert 'href="../script.py"' in guide
    assert 'href="https://example.com/guide.md"' in guide
