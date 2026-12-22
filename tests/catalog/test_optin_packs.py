"""Opt-in packs vendored with `kit source add` (2026-11-08, 2026-12-22): standard policy only,
never default.

Each pack installs exactly its own skills on top of core; no profile and no restricted install
ever carries them; every vendored file still matches sources.lock.json.
"""

from __future__ import annotations

import json

import pytest

from kit import catalog, sources
from kit.model import EXIT_PARTIAL, EXIT_READY
from tests.catalog.test_sources import run, skill_names
from tests.conftest import KIT_ROOT

PACKS = {
    "eng-patterns": [
        "accessibility",
        "api-design",
        "architecture-decision-records",
        "database-migrations",
        "error-handling",
        "python-testing",
        "regex-vs-llm-structured-text",
    ],
    "lean": ["ponytail", "ponytail-audit", "ponytail-debt", "ponytail-gain", "ponytail-review"],
    "cloudflare": [
        "agents-sdk",
        "cloudflare-app-bootstrap",
        "cloudflare-one-migrations",
        "durable-objects",
        "frameworks-on-cloudflare",
        "k2",
        "sandbox-migrate-to-next",
        "sandbox-next",
        "sandbox-stable",
        "workers-best-practices",
        "workers-development",
        "workers-profiling",
        "wrangler",
    ],
    "motion": [
        "animate",
        "animate-expo",
        "animation-performance",
        "animation-vocabulary",
        "apple-design",
        "ask-sonner",
        "break-ui",
        "choreograph",
        "find-animation-opportunities",
        "improve-animations",
        "mobile-native",
        "pick-ui-library",
        "prototype",
        "remove-animations",
        "review-animations",
        "write-swift",
    ],
    "planning-extras": ["domain-modeling", "handoff", "to-spec"],
    "skill-tooling": ["skill-inspector", "skillevaluator"],
    # 2026-12-22: academic papers, game development and desktop observation
    "paper": [
        "bestpaper-writing",
        "compare-research-methods",
        "decompose-review-modules",
        "locate-review-research-gap",
        "map-literature-contradictions",
        "nature-citation",
        "nature-data",
        "nature-experiment-log",
        "nature-literature-pipeline",
        "nature-paper-xray",
        "nature-paper2ppt",
        "nature-paper2word",
        "nature-polishing",
        "nature-reader",
        "nature-ref-verifier",
        "nature-response",
        "nature-reviewer",
        "nature-rockmech",
        "nature-shared",
        "nature-social-science",
        "nature-statistics",
        "nature-writing",
        "refine-literature-question",
    ],
    "gamedev": [
        "ai-behavior-trees-utility-ai",
        "audio-design",
        "bevy-ecs",
        "camera-systems",
        "card-game",
        "create-game-assets",
        "defold-core",
        "dialogue-systems",
        "ebitengine-game",
        "fps-shooter",
        "game-ai",
        "game-docs",
        "game-engagement-ideas",
        "game-feel",
        "game-jam",
        "game-loop",
        "game-ui-ux",
        "game-visuals",
        "godot-2d-movement",
        "godot-3d-essentials",
        "godot-animation",
        "godot-audio",
        "godot-csharp",
        "godot-export",
        "godot-gdscript",
        "godot-gdscript-headless-testing",
        "godot-multiplayer",
        "godot-nodes-scenes",
        "godot-physics",
        "godot-resources",
        "godot-shaders",
        "godot-signals-groups",
        "godot-tilemap",
        "godot-ui-control",
        "input-systems",
        "itch-publish",
        "level-design",
        "love2d-core",
        "performance-optimization",
        "phaser-arcade-physics",
        "phaser-core",
        "physics-tuning",
        "pixijs-rendering",
        "platformer",
        "procedural-gen",
        "prototype-fast",
        "puzzle",
        "pygame-core",
        "roblox-characters",
        "roblox-datastores",
        "roblox-luau",
        "roblox-networking",
        "roblox-physics",
        "roblox-simulator-economy",
        "roblox-studio-workflow",
        "roblox-ui",
        "roguelike",
        "rpg",
        "save-systems",
        "shader-programming",
        "steam-publish",
        "survival-crafting",
        "threejs-gltf-loading",
        "threejs-materials-lighting",
        "threejs-scene-setup",
        "tower-defense",
        "unity-animation",
        "unity-build-pipeline",
        "unity-build-size",
        "unity-csharp-scripting",
        "unity-input-system",
        "unity-navmesh",
        "unity-physics",
        "unity-scriptableobjects",
        "unity-tilemap-2d",
        "unreal-behavior-trees",
        "unreal-blueprints",
        "unreal-cpp-gameplay",
        "unreal-enhanced-input",
        "unreal-niagara",
        "unreal-packaging",
        "visual-novel",
        "web-game-assets",
        "web-game-performance",
        "web-game-playtest",
    ],
    "desktop": ["open-skydive"],
}
NEW = sorted({name for names in PACKS.values() for name in names})
ROOTS = (".agents/skills", ".claude/skills")
PROFILES = sorted(p.stem for p in (KIT_ROOT / "profiles").glob("*.json"))


def install(kit_root, workspace, profile, policy="standard"):
    workspace.mkdir(parents=True, exist_ok=True)
    argv = ["install", "--agent", "both", "--profile", profile, "--policy", policy]
    code, out = run(kit_root, workspace, *argv, "--offline", "--no-mcp")
    assert code in (EXIT_READY, EXIT_PARTIAL), out
    found = {root: skill_names(workspace / root) for root in ROOTS}
    assert found[ROOTS[0]] == found[ROOTS[1]]  # both agents get the same skills
    return found[ROOTS[0]]


def test_pack_files_exist_and_are_listed(kit_root, workspace):
    code, out = run(kit_root, workspace, "profiles", "list")
    assert code == EXIT_READY
    for pack in PACKS:
        data = json.loads((kit_root / f"profiles/packs/{pack}.json").read_text(encoding="utf-8"))
        assert data["kind"] == "pack" and data["name"] == pack
        assert "opt-in" in data["description"].lower()
        assert "standard" in data["description"]
        assert f"  {pack} " in out


def test_catalog_entries_are_standard_only_and_in_their_pack_only(kit_root):
    entries = catalog.load_all(kit_root)
    for pack, names in PACKS.items():
        for name in names:
            options = entries[name]
            assert len(options) == 1, name  # no same-name skill elsewhere in the kit
            entry = options[0]
            assert entry.policies == ["standard"], name
            assert entry.packs == [pack], name
            assert entry.origin.startswith("source:"), name


@pytest.mark.parametrize("pack", sorted(PACKS))
def test_pack_adds_exactly_its_skills_to_core(kit_root, tmp_path, pack):
    core = install(kit_root, tmp_path / "core", "core")
    both = install(kit_root, tmp_path / "pack", f"core,{pack}")
    assert sorted(set(both) - set(core)) == sorted(PACKS[pack])
    assert set(core) <= set(both)


@pytest.mark.parametrize("pack", sorted(PACKS))
def test_restricted_never_installs_the_pack(kit_root, workspace, pack):
    found = install(kit_root, workspace, f"core,{pack}", policy="restricted")
    assert not set(found) & set(NEW)


@pytest.mark.parametrize("policy", ["standard", "restricted"])
@pytest.mark.parametrize("profile", PROFILES)
def test_no_profile_installs_them(kit_root, workspace, profile, policy):
    found = install(kit_root, workspace, profile, policy=policy)
    assert not set(found) & set(NEW), profile


def test_default_install_has_none_of_them(kit_root, workspace):
    code, out = run(kit_root, workspace, "install", "--agent", "both", "--offline", "--no-mcp")
    assert code in (EXIT_READY, EXIT_PARTIAL), out
    for root in ROOTS:
        assert not set(skill_names(workspace / root)) & set(NEW)


def test_profiles_do_not_name_them(kit_root):
    for path in sorted((kit_root / "profiles").rglob("*.json")):
        if path.parent.name == "packs" and path.stem in PACKS:
            continue
        text = path.read_text(encoding="utf-8")
        for name in NEW:
            assert f'"{name}"' not in text, (path.name, name)


def test_vendored_files_match_the_lock(kit_root):
    assert sources.check(kit_root) == []
    lock = json.loads((kit_root / "sources.lock.json").read_text(encoding="utf-8"))
    by_pack = {}
    for entry in lock["sources"]:
        for pack in entry.get("packs", []):
            by_pack.setdefault(pack, []).append(entry)
    for pack in PACKS:
        entries = by_pack[pack]
        # skill-tooling takes one skill from each of two NVIDIA repositories; paper takes three
        # repositories and gamedev two (2026-12-22)
        assert len(entries) == {"skill-tooling": 2, "paper": 3, "gamedev": 2}.get(pack, 1), pack
        for entry in entries:
            assert entry["risk"] in ("low", "medium")
            assert entry["added_by"] == "source add"
            assert entry["integration"] == "vendored-verbatim"
            assert len(entry["commit"]) == 40
            for rel in entry["files"]:
                assert (kit_root / rel).is_file(), rel


def test_adding_packs_to_an_installed_project_only_adds_their_skills(kit_root, workspace):
    """The README line: re-running install with the new packs keeps what is there, adds the rest."""
    first = install(kit_root, workspace, "core,hitl")  # the default install
    before = {
        p: p.read_bytes() for root in ROOTS for p in (workspace / root).rglob("*") if p.is_file()
    }
    after = install(kit_root, workspace, "core,hitl,paper,gamedev")
    assert sorted(set(after) - set(first)) == sorted(PACKS["paper"] + PACKS["gamedev"])
    for path, data in before.items():
        assert path.read_bytes() == data, path  # nothing already installed is rewritten
    again = install(kit_root, workspace, "core,hitl,paper,gamedev")
    assert again == after
