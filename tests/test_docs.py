"""Keep the written chapters honest: code blocks run and internal links resolve."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
PAGES = [p for p in ROOT.rglob("*.md") if not {".venv", "node_modules", ".pytest_cache"} & set(p.parts)]
BLOCKS = [
    pytest.param(code, id=f"{p.name}-{i}")
    for p in sorted(PAGES)
    if p.parent.name == "docs"
    for i, code in enumerate(re.findall(r"^```python\n(.*?)^```", p.read_text(encoding="utf-8"), re.DOTALL | re.MULTILINE))
]


@pytest.mark.parametrize("code", BLOCKS)
def test_code_block_runs(code):
    exec(compile(code, "doc", "exec"), {"__name__": "doc"})  # noqa: S102 - our own docs


def slug(heading: str) -> str:
    return re.sub(r"[^\w\- ]", "", heading.lower()).strip().replace(" ", "-")


def test_internal_links_resolve():
    broken = []
    for page in PAGES:
        prose = re.sub(r"^```.*?^```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL | re.MULTILINE)
        prose = re.sub(r"`[^`\n]+`", "", prose)  # code is not a link
        for link in re.findall(r"\]\(([^)\s]+)\)", prose):
            if link.startswith(("http", "mailto:")):
                continue
            path, _, anchor = link.partition("#")
            target = (page.parent / path).resolve() if path else page
            if not target.exists():
                broken.append(f"{page.name}: {link}")
            elif anchor:
                headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.MULTILINE)
                if anchor not in map(slug, headings):
                    broken.append(f"{page.name}: {link}")
    assert not broken
