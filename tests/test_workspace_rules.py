"""Every generated project carries the project workspace rules, in every configuration.

They are rendered with plain Copier (as `copier copy` would), so a project that never saw a generator CLI gets them.
They must hold in both layouts (the repository as `<project>/repo/` or standing alone), name no CLI and no personal
directory, and leave `CLAUDE.md` as an import of `AGENTS.md`.
"""

from __future__ import annotations

import re
from pathlib import Path

SECTION = "## Project workspace and artifacts"
SIBLINGS = ("`private/`", "`state/`", "`artifacts/`", "`cache/`")
PERSONAL = re.compile(r"~/|/Users/|/home/|\bDeveloper/", re.IGNORECASE)


def _section(agents: str) -> str:
    start = agents.index(SECTION)
    end = agents.index("\n## ", start + len(SECTION))
    return agents[start:end]


def test_every_configuration_carries_the_rules_in_agents_md(config_app) -> None:
    _, project = config_app
    agents = (project / "AGENTS.md").read_text()
    assert agents.count(SECTION) == 1
    assert agents.index("## Working agreement") < agents.index(SECTION) < agents.index("## Secure coding")
    section = " ".join(_section(agents).split())  # wording, not line wrapping
    assert "**Managed layout:**" in section and "**Legacy layout:**" in section
    assert all(name in section for name in SIBLINGS) and "only `repo/` is a Git repository" in section
    assert "PROJECT_ARTIFACTS_DIR" in section and "true exit status" in section
    assert "never deleted automatically" in section and "no unattended deletion" in section


def test_every_configuration_explains_the_layout_in_its_readme(config_app) -> None:
    _, project = config_app
    readme = (project / "README.md").read_text()
    assert readme.count("## Project workspace\n") == 1
    assert readme.index("## AI-assisted development") < readme.index("## Project workspace\n") < readme.index("## UI components")
    assert "`<project>/repo/`" in readme and "**Standalone:**" in readme and all(name in readme for name in SIBLINGS)


def test_claude_md_still_imports_agents_md(config_app) -> None:
    _, project = config_app
    assert (project / "CLAUDE.md").read_text().strip() == "@AGENTS.md"


def test_the_rules_name_no_generator_and_no_personal_directory(config_app) -> None:
    _, project = config_app
    for name in ("AGENTS.md", "README.md"):
        text = (project / name).read_text()
        assert "devkit" not in text.lower(), name
        assert not PERSONAL.search(text), (name, PERSONAL.search(text))


def test_nothing_outside_the_repository_is_rendered(config_app) -> None:
    """The template renders a repository, never a workspace: no sibling directory and no path above the destination."""
    _, project = config_app
    assert not any((project / name.strip("`/")).exists() for name in SIBLINGS)
    assert not (project / "repo").exists()
    assert all(project in path.parents for path in project.rglob("*"))


def test_project_rules_supplement_global_instructions_and_never_relax_them(config_app) -> None:
    """A generated AGENTS.md adds project rules on top of a person's or organization's global agent instructions."""
    _, project = config_app
    agents = (project / "AGENTS.md").read_text()
    agreement = agents[agents.index("## Working agreement") : agents.index("\n## ", agents.index("## Working agreement") + 1)]
    assert "supplement any global agent instructions" in agreement and "follow the stricter one" in agreement
    assert "nothing here relaxes a broader control" in agreement
