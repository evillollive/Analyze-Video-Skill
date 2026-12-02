"""The README's install lines must match the marketplace and plugin names."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(name):
    return json.loads((ROOT / ".claude-plugin" / name).read_text(encoding="utf-8"))


def test_marketplace_lists_this_plugin():
    marketplace = _load("marketplace.json")
    plugin = _load("plugin.json")
    names = [entry["name"] for entry in marketplace["plugins"]]
    assert plugin["name"] in names
    entry = next(e for e in marketplace["plugins"] if e["name"] == plugin["name"])
    assert entry["source"] == "./"


def test_readme_install_lines_match_manifests():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    marketplace = _load("marketplace.json")["name"]
    plugin = _load("plugin.json")["name"]
    expected = [
        f"/plugin install {plugin} --marketplace evillollive/analyze-video-skill",
        "/plugin marketplace add evillollive/Analyze-Video-Skill",
        f"/plugin install {plugin}@{marketplace}",
        f"/plugin marketplace update {marketplace}",
    ]
    for line in expected:
        assert line in readme, f"README is missing install line: {line}"


def test_readme_jump_link_target_exists():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "(#install-in-60-seconds)" in readme
    assert "\n## Install in 60 seconds\n" in readme
    assert "\n### When a site blocks the download\n" in readme
