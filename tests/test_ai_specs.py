"""Tests verifying AI specification integrity and preventing documentation drift.

Gate set for docs/tech/docs-charter.md:
  - AGENTS.md stays compact and routes to docs/README.md
  - docs/README.md links resolve and no live page in docs/{reference,tech}/ is orphaned
  - Live-area relative links resolve (upstream/ + archive/ are frozen and exempt)
  - Active docs/{tech,reference}/ backtick repo paths exist on disk
  - ROADMAP status vocabulary stays canonical
  - CLI commands stay documented in docs/reference/operation-map.md
  - README links and anchors resolve
  - Dissolved paths (llms-wiki/, configs/, assets/wallpapers) banned from live docs
  - CLI help text clean of retired commands
  - Presets and modular Parts match declared contract
"""

import re
import unittest
from pathlib import Path


_FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})(.*)$")
_INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
_PLACEHOLDER_CHARS = set("*?<>|{}()[]\"'$,;")
_REPO_PATH_PREFIXES = (
    "laxland/",
    "plugins/",
    "tests/",
    "packaging/",
    "docs/",
)


class TestAISpecs(unittest.TestCase):
    """Ensure AI directives, architecture docs, and index links stay unbroken."""

    def setUp(self):
        self.root_dir = Path(__file__).resolve().parent.parent
        self.docs_dir = self.root_dir / "docs"
        self.docs_index = self.docs_dir / "README.md"
        self.agents_md = self.root_dir / "AGENTS.md"

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _live_md_files(self):
        """Live-area markdown: root AGENTS.md, root ROADMAP.md, and
        every docs/ page outside upstream/ and archive/."""
        files = [
            self.root_dir / "AGENTS.md",
            self.root_dir / "ROADMAP.md",
        ]
        for page in sorted(self.docs_dir.rglob("*.md")):
            rel = page.relative_to(self.docs_dir).as_posix()
            if rel.startswith(("upstream/", "archive/")):
                continue
            files.append(page)
        return files

    @staticmethod
    def _relative_links(text):
        for match in re.findall(r"\]\(([^)]+)\)", text):
            link = match.split("#", 1)[0].strip()
            if link and not link.startswith(("http://", "https://", "mailto:")):
                yield link

    @staticmethod
    def _iter_lines_outside_fences(text):
        fence = None
        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            match = _FENCE_RE.match(raw_line)
            if match:
                marker, tail = match.groups()
                if fence is None:
                    fence = marker
                elif marker[0] == fence[0] and len(marker) >= len(fence) and not tail.strip():
                    fence = None
                continue
            if fence is not None:
                continue
            yield line_no, raw_line

    # ------------------------------------------------------------------
    # AGENTS.md contract
    # ------------------------------------------------------------------

    def test_agents_md_exists_and_compact(self):
        """AGENTS.md must exist at root, be concise (~100 lines), and reference routing."""
        self.assertTrue(self.agents_md.is_file(), "AGENTS.md must exist at root")
        content = self.agents_md.read_text(encoding="utf-8")
        lines = content.strip().splitlines()
        self.assertLess(len(lines), 150, f"AGENTS.md should stay concise, got {len(lines)} lines")
        self.assertIn("docs/README.md", content)
        self.assertIn("必读文档契约", content)

    def test_agents_md_links_resolve(self):
        """Every relative link in AGENTS.md must resolve."""
        for agents in (self.agents_md,):
            for link in self._relative_links(agents.read_text(encoding="utf-8")):
                target = (agents.parent / link).resolve()
                self.assertTrue(target.exists(), f"Broken link in {agents.name}: {link} -> {target}")

    # ------------------------------------------------------------------
    # docs/README.md index
    # ------------------------------------------------------------------

    def test_docs_index_links_resolve(self):
        """Every link referenced in docs/README.md must resolve to an existing non-empty file."""
        self.assertTrue(self.docs_index.is_file(), "docs/README.md must exist")
        self.assertFalse((self.root_dir / "llms-wiki").exists(), "retired llms-wiki/ must stay deleted")
        self.assertFalse((self.root_dir / "fork-notes").exists(), "top-level fork-notes/ moved to docs/archive/fork-notes/")
        content = self.docs_index.read_text(encoding="utf-8")
        links = list(self._relative_links(content))
        self.assertGreater(len(links), 15, "docs/README.md should index core architecture topics")

        for link in links:
            target = (self.docs_dir / link).resolve()
            self.assertTrue(target.exists(), f"Broken link in docs/README.md: {link} -> {target}")
            self.assertGreater(target.stat().st_size, 0, f"Referenced file is empty: {target}")

    def test_docs_index_covers_all_live_pages(self):
        """Bidirectional index closure: every live docs/{reference,tech} page is indexed in docs/README.md."""
        content = self.docs_index.read_text(encoding="utf-8")
        ref_pages = list((self.docs_dir / "reference").glob("*.md"))
        tech_pages = list((self.docs_dir / "tech").glob("*.md"))
        self.assertGreater(len(ref_pages), 0, "docs/reference/ must contain reference pages")
        self.assertGreater(len(tech_pages), 0, "docs/tech/ must contain tech spec pages")

        for page in self._live_md_files():
            if page == self.docs_index or not page.is_relative_to(self.docs_dir):
                continue
            name = page.relative_to(self.docs_dir).as_posix()
            self.assertIn(f"({name})", content, f"Live page not indexed in docs/README.md: {name}")

    def test_new_domain_topics_indexed(self):
        """Ensure live domain topics and single archive/upstream pointers are indexed in docs/README.md."""
        content = self.docs_index.read_text(encoding="utf-8")
        for topic in (
            "reference/operation-map.md",
            "reference/manifest-schema.md",
            "tech/i18n.md",
            "tech/writing-voice.md",
            "tech/changelog-spec.md",
            "tech/tui-charter.md",
            "tech/tui-design-system.md",
            "tech/vision.md",
            "tech/docs-charter.md",
            "tech/distro-compatibility.md",
            "tech/fork-rules.md",
            "upstream/noctalia/00_INDEX.md",
            "archive/README.md",
            "archive/roadmap-history.md",
        ):
            self.assertIn(topic, content, f"Domain topic {topic} must be indexed in docs/README.md")

        # Frozen archive pages stay behind archive/README.md rather than duplicating in docs/README.md.
        archive_index = (self.docs_dir / "archive" / "README.md").read_text(encoding="utf-8")
        for archived in (
            "assets-deploy.md",
            "backup-snapshot.md",
            "packaging.md",
            "agent-rules-provenance.md",
        ):
            self.assertNotIn(archived, content, f"Archived page {archived} should not be duplicated in docs/README.md")
            self.assertIn(archived, archive_index, f"Archived page {archived} must be indexed in docs/archive/README.md")

    # ------------------------------------------------------------------
    # Live-area link & path hygiene (docs-charter: L2 pages must not dangle)
    # ------------------------------------------------------------------

    def test_live_docs_links_resolve(self):
        """Every relative link in the live area must resolve; upstream/ and archive/ are frozen-exempt."""
        checked = 0
        for page in self._live_md_files():
            for link in self._relative_links(page.read_text(encoding="utf-8")):
                target = (page.parent / link).resolve()
                self.assertTrue(
                    target.exists(),
                    f"Broken live-area link in {page.relative_to(self.root_dir)}: {link} -> {target}",
                )
                checked += 1
        self.assertGreater(checked, 30, "Live-area link scan should cover the real doc graph")

    def test_live_docs_backtick_repo_paths_exist(self):
        """Every concrete repo path cited in backticks inside docs/{tech,reference}/*.md must exist on disk."""
        active_pages = sorted((self.docs_dir / "tech").glob("*.md")) + sorted(
            (self.docs_dir / "reference").glob("*.md")
        )
        checked = 0
        stale = []
        for page in active_pages:
            rel_page = page.relative_to(self.root_dir).as_posix()
            text = page.read_text(encoding="utf-8")
            for line_no, raw_line in self._iter_lines_outside_fences(text):
                for match in _INLINE_CODE_RE.finditer(raw_line):
                    token = match.group(2).strip()
                    if not token or " " in token:
                        continue
                    if any(ch in _PLACEHOLDER_CHARS for ch in token) or "..." in token or "…" in token:
                        continue
                    if token != "install.sh" and not token.startswith(_REPO_PATH_PREFIXES):
                        continue
                    checked += 1
                    candidate = (self.root_dir / token).resolve()
                    if not candidate.exists():
                        stale.append(f"{rel_page}:{line_no}: `{token}`")

        self.assertGreaterEqual(checked, 50, "Backtick repo-path scan should cover active docs")
        self.assertEqual(stale, [], "Stale backtick repo paths in active docs:\n" + "\n".join(stale))

    def test_live_docs_do_not_reference_dissolved_paths(self):
        """Retired locations must not creep back into live docs."""
        banned = (
            "llms-wiki/",
            "llms.txt",
            "shell/wiki/",
            "wiki/tree-inventory",
            "wiki/upstream-docs",
            "noctalia-llm-docs",
        )
        for page in self._live_md_files():
            text = page.read_text(encoding="utf-8")
            for fragment in banned:
                self.assertNotIn(
                    fragment,
                    text,
                    f"{page.relative_to(self.root_dir)} still references retired path: {fragment}",
                )

        # Stricter checks for paths retired in KM3.5 (exempting ROADMAP ledger)
        km35_banned = ("configs/", "template_registry")
        for page in self._live_md_files():
            if page.name == "ROADMAP.md":
                continue
            text = page.read_text(encoding="utf-8")
            for fragment in km35_banned:
                self.assertNotIn(
                    fragment,
                    text,
                    f"{page.relative_to(self.root_dir)} still references retired path: {fragment}",
                )

        # Stricter checks for paths retired in P4 (exempting ROADMAP.md changelog)
        p4_banned = ("laxland/kernel", "laxland/desktop", "laxland/pkg", "laxland/installer", "laxland/core.py")
        for page in self._live_md_files():
            if page.name in ("ROADMAP.md",):
                continue
            text = page.read_text(encoding="utf-8")
            for fragment in p4_banned:
                self.assertNotIn(
                    fragment,
                    text,
                    f"{page.relative_to(self.root_dir)} still references dissolved P4 path: {fragment}",
                )

    # ------------------------------------------------------------------
    # ROADMAP zoom structure (docs-charter: <=120 lines, WIP <=3)
    # ------------------------------------------------------------------

    def test_roadmap_zoom_structure(self):
        """ROADMAP.md follows the zoom-lens layout: section == status, bounded WIP."""
        root_roadmap = (self.root_dir / "ROADMAP.md").read_text(encoding="utf-8")
        lines = root_roadmap.splitlines()
        self.assertLessEqual(
            len(lines), 120, f"ROADMAP.md must stay <= 120 lines, got {len(lines)}"
        )

        expected_sections = (
            "## 进行中",
            "## 待验收（实机过目，勾完归档）",
            "## 待办队列",
            "## 归档与挂起",
        )
        for sec in expected_sections:
            self.assertIn(sec, lines, f"ROADMAP.md missing canonical section: {sec}")

        # Parse ## 进行中 into ### blocks.
        wip_blocks = []
        current_block = None
        in_wip = False
        in_accept = False
        accept_lines = []
        for line in lines:
            if line.startswith("## "):
                if current_block is not None:
                    wip_blocks.append(current_block)
                    current_block = None
                in_wip = line == "## 进行中"
                in_accept = line == "## 待验收（实机过目，勾完归档）"
                continue
            if in_wip:
                if line.startswith("### "):
                    if current_block is not None:
                        wip_blocks.append(current_block)
                    current_block = [line]
                elif current_block is not None:
                    current_block.append(line)
            elif in_accept:
                accept_lines.append(line)
        if current_block is not None:
            wip_blocks.append(current_block)

        self.assertLessEqual(
            len(wip_blocks), 3, f"ROADMAP ## 进行中 must have <= 3 items, got {len(wip_blocks)}"
        )
        for block in wip_blocks:
            trimmed = list(block)
            while trimmed and not trimmed[-1].strip():
                trimmed.pop()
            self.assertLessEqual(
                len(trimmed),
                12,
                f"ROADMAP WIP block exceeds 12 lines ({len(trimmed)}): {trimmed[0]}",
            )

        accept_text = "\n".join(accept_lines)
        self.assertTrue(
            "- [ ]" in accept_text or "暂无" in accept_text,
            "ROADMAP ## 待验收 must list '- [ ]' checks or an explicit empty placeholder",
        )

    def test_agents_harness_valid(self):
        """.agents/hooks.json and .agents/skills/*/SKILL.md must be valid and concise."""
        import json

        hooks_path = self.root_dir / ".agents" / "hooks.json"
        self.assertTrue(hooks_path.is_file(), ".agents/hooks.json must exist")
        hooks_data = json.loads(hooks_path.read_text(encoding="utf-8"))
        self.assertIsInstance(hooks_data, dict)
        seen_events = set()
        for spec in hooks_data.values():
            if isinstance(spec, dict):
                seen_events.update(spec.keys())
        for event in ("SessionStart", "PreToolUse", "Stop"):
            self.assertIn(event, seen_events, f".agents/hooks.json missing event: {event}")

        skills_dir = self.root_dir / ".agents" / "skills"
        skill_files = sorted(skills_dir.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 3, "Expected at least 3 workspace skills")
        for sf in skill_files:
            text = sf.read_text(encoding="utf-8")
            lines = text.splitlines()
            self.assertLessEqual(len(lines), 60, f"{sf.relative_to(self.root_dir)} exceeds 60 lines")
            self.assertTrue(text.startswith("---\n"), f"{sf.name} must start with YAML frontmatter")
            self.assertIn("\nname:", text, f"{sf.name} missing frontmatter name")
            self.assertIn("\ndescription:", text, f"{sf.name} missing frontmatter description")

    # ------------------------------------------------------------------
    # Plugin-model death registry (archived to docs/archive/roadmap-history.md)
    # ------------------------------------------------------------------

    def test_death_registry_cleared(self):
        """KM5 gate: plugin-model.md §7 points to the frozen archive table in
        docs/archive/roadmap-history.md, and every archived row carries the
        (已执法) mark. 退役清单不空，KM5 不算完成."""
        plugin_model = (self.docs_dir / "tech" / "plugin-model.md").read_text(encoding="utf-8")
        self.assertIn(
            "../archive/roadmap-history.md",
            plugin_model,
            "docs/tech/plugin-model.md §7 must link to ../archive/roadmap-history.md",
        )

        archived = (self.docs_dir / "archive" / "roadmap-history.md").read_text(encoding="utf-8")
        death_table_started = False
        rows_checked = 0
        for line in archived.splitlines():
            if line.startswith("| 死刑对象"):
                death_table_started = True
                continue
            if not death_table_started:
                continue
            if not line.startswith("|"):
                break
            if "---" in line:
                continue
            rows_checked += 1
            self.assertIn(
                "已执法", line,
                f"un-enforced death-row object remains in archived registry: {line}",
            )
        self.assertGreater(rows_checked, 10, "archived death registry table must remain intact in roadmap-history.md")

    def test_km5_death_row_enforced(self):
        """KM5 enforcement step: install.sh demoted to a one-time bootstrap
        handing off to the dedicated launcher; laxland/migrations/ liquidated.
        The interactive menu world was retained by author ruling."""
        root = self.root_dir
        # 1. Archived death registry records install.sh enforced and no withdrawn cli.py row.
        archived = (self.docs_dir / "archive" / "roadmap-history.md").read_text(encoding="utf-8")
        rows = [line for line in archived.splitlines() if line.startswith("|")]
        self.assertTrue(
            any("`install.sh` 安装器职责" in row and "KM5（已执法" in row for row in rows),
            "archived death registry must record install.sh KM5（已执法）",
        )
        self.assertFalse(
            any("硬编码专用命令" in row for row in rows),
            "the withdrawn cli.py death-row registration must stay absent from the archived table",
        )

        # 2. Physical absence of migrations; presence of the launcher.
        self.assertFalse((root / "laxland" / "migrations").exists())
        launcher = root / "laxland" / "launcher.sh"
        self.assertTrue(launcher.is_file())
        self.assertTrue(launcher.stat().st_mode & 0o111, "launcher must be executable")

        # 3. Engine holds zero references to the retired package.
        for py in sorted((root / "laxland").rglob("*.py")):
            text = py.read_text(encoding="utf-8")
            self.assertNotIn(
                "laxland.migrations", text,
                f"{py.relative_to(root)} still references laxland.migrations",
            )

        # 4. install.sh = one-time bootstrap: hands off to the launcher with no
        # argument passthrough, and its completeness checklist no longer
        # enumerates the retired migrations package.
        install_sh = (root / "install.sh").read_text(encoding="utf-8")
        self.assertIn("laxland/launcher.sh", install_sh)
        self.assertNotIn("migrations", install_sh)

    def test_km3_module_death_row_enforced(self):
        """KM3 enforcement step: laxland/modules/ is physically deleted — the
        dedicated business modules live on as plugins/<plugin>/hooks/ scripts,
        and the engine holds zero references.
        """
        # 1. Physical absence of the package.
        self.assertFalse((self.root_dir / "laxland" / "modules").exists())

        # 2. Zero engine references to the retired package.
        for py in (self.root_dir / "laxland").rglob("*.py"):
            self.assertNotIn(
                "laxland.modules",
                py.read_text(encoding="utf-8"),
                f"{py.relative_to(self.root_dir)} still references the retired laxland.modules package",
            )

        # 3. The retired doc page is gone and not indexed.
        self.assertFalse((self.docs_dir / "tech" / "modules.md").exists())
        docs_index = self.docs_index.read_text(encoding="utf-8")
        self.assertNotIn("modules.md", docs_index)

        # 4. The plugin-owned hook scripts took over.
        hooks = self.root_dir / "plugins"
        for plugin, name in (
            ("fcitx5-rime", "activate"), ("fcitx5-rime", "deactivate"),
            ("fish", "install-fisher"), ("fish", "remove-fisher"),
            ("greeter", "activate"), ("greeter", "deactivate"),
            ("noctalia", "render-gtk"), ("noctalia", "remove-gtk-css"),
        ):
            self.assertTrue((hooks / plugin / "hooks" / name).is_file(), f"{plugin}/hooks/{name}")

    def test_km1_death_row_enforced(self):
        """KM1 enforcement step: the three sidecar mechanisms are physically
        deleted — the blueprint carries no trace, and the engine holds zero references.
        """
        # 1. Physical absence in the blueprint.
        configs = self.root_dir / "plugins"
        self.assertFalse((configs / ".optional-apps.toml").exists())
        self.assertFalse((configs / "starship.toml").exists())
        self.assertEqual(list(configs.glob("**/*.module.toml")), [])
        # The single-file degenerate was upgraded to a proper plugin directory.
        self.assertTrue((configs / "starship" / "starship.toml").is_file())
        self.assertTrue((configs / "starship" / "manifest.toml").is_file())

        # 2. Engine source holds zero references to the dead names.
        for py in sorted((self.root_dir / "laxland").rglob("*.py")):
            text = py.read_text(encoding="utf-8")
            for dead in (".module.toml", ".optional-apps.toml"):
                self.assertNotIn(dead, text, f"{py.relative_to(self.root_dir)} still references {dead}")

    # ------------------------------------------------------------------
    # CLI command mapping
    # ------------------------------------------------------------------

    def test_km3_5_death_row_enforced(self):
        """KM3.5 enforcement step: the old world is physically gone — blueprint
        renamed, assets bypass executed, zero-file fake plugins relocated,
        template registry deleted, kernel physically layered. R0-2 supersedes
        the catalog relocation: the declarations moved back into the blueprint
        as manifest-only plugin dirs."""
        root = self.root_dir
        plugin_model = (self.docs_dir / "tech" / "plugin-model.md").read_text(encoding="utf-8")

        # 1. Physical absence / presence.
        self.assertFalse((root / "configs").exists(), "blueprint must be renamed")
        plugins = root / "plugins"
        self.assertTrue(plugins.is_dir())
        self.assertFalse((root / "assets").exists())
        self.assertTrue((plugins / "wallpapers" / "hooks" / "install-pack").is_file())
        self.assertTrue((plugins / "wallpapers" / "manifest.toml").is_file())
        self.assertFalse((root / "laxland" / "template_registry.py").exists())
        self.assertFalse((root / "laxland" / "deps.py").exists(), "supply must live in pkg/")
        self.assertFalse((root / "laxland" / "network.py").exists())
        self.assertFalse((root / "laxland" / "doctor.py").exists())
        self.assertFalse((root / "laxland" / "sysdoctor.py").exists(), "moved to system/doctor.py")
        self.assertFalse((root / "laxland" / "compositors.py").exists(), "moved to system/compositors.py")
        self.assertFalse((root / "laxland" / "sources.py").exists(), "moved to deploy/sources.py")
        self.assertFalse((root / "laxland" / "tui.py").exists(), "moved to installer/tui.py")
        self.assertFalse((root / "laxland" / "kernel").exists(), "P4: kernel liquidated")
        self.assertFalse((root / "laxland" / "core.py").exists(), "4-pillar: core.py liquidated")
        self.assertFalse((root / "laxland" / "constants.py").exists(), "merged into core")
        self.assertFalse((root / "laxland" / "i18n.py").exists(), "merged into system/i18n.py")
        for sub in ("deploy", "state", "system", "tui"):
            self.assertTrue((root / "laxland" / sub).is_dir(), sub)
        for dead in ("desktop", "installer", "pkg", "kernel", "core.py"):
            self.assertFalse((root / "laxland" / dead).exists())
        self.assertTrue((root / "packaging" / "gen-deps.py").is_file())
        self.assertFalse((root / "laxland" / "packaging").exists())
        self.assertFalse((root / "catalog.toml").exists(),
                         "R0-2 catalog 并轨：供给声明住各插件 manifest，根清单处决")
        self.assertFalse((root / "laxland" / "pkg" / "catalog.py").exists())

        # 2. The packages-only supply surface is executed: the 18 manifest-only
        # recommendation plugins are gone, no shipped manifest declares the
        # retired keys, and the personal icon overlay ships real config.
        retired_keys = ("deploy", "detect")
        shipped = [d for d in plugins.iterdir() if d.is_dir()]
        for d in shipped:
            mpath = d / "manifest.toml"
            if mpath.is_file():
                text = mpath.read_text(encoding="utf-8")
                for dead in retired_keys:
                    for line in text.splitlines():
                        self.assertNotRegex(
                            line, rf"^\s*{dead}\s*=",
                            f"{d.name} still declares the retired key '{dead}'",
                        )
        self.assertEqual(len(shipped), 19, "real plugins (13 baseline + umbriel + 3 theme/icon + nautilus + mpv)")
        self.assertTrue((plugins / "icons" / "index.theme").is_file())
        self.assertTrue((plugins / "gtk-theme" / "gtk-4.0.css").is_file())
        self.assertTrue((plugins / "qt-theme" / "kde-material-you.colors").is_file())
        self.assertTrue((plugins / "nautilus" / "laxland_open_terminal.py").is_file())
        self.assertTrue((plugins / "nautilus" / "laxland_copy_path.py").is_file())
        self.assertTrue((plugins / "mpv" / "mpv.conf").is_file())
        for gone in ("telegram", "steam", "vscode", "shelly", "quickshell"):
            self.assertFalse((plugins / gone).exists(), f"{gone} supply plugin must be gone")

        # 3. The engine holds zero references to the dead names.
        for py in sorted((root / "laxland").rglob("*.py")):
            text = py.read_text(encoding="utf-8")
            for dead in ("template_registry", "laxland.constants", "laxland.i18n",
                         "laxland.deps", "laxland.network", "deploy_wallpapers",
                         "pkg.catalog", "install_optional_apps",
                         "run_optional_apps_menu_loop", "deploy_declared",
                         "laxland.kernel", "laxland.sysdoctor", "laxland.compositors",
                         # laxland.tui is reborn as the T2 Textual package;
                         # the dead single-file laxland/tui.py stays asserted absent above.
                         "laxland.sources", "laxland.core",
                         "laxland.desktop", "laxland.installer", "laxland.pkg"):
                self.assertNotIn(dead, text, f"{py.relative_to(root)} still references {dead}")
            # R0-2 步 5 追加：退役字段可能只剩「属性访问」消费者（字符串扫描
            # 抓不到）——`m.detect` 漏网曾让组件菜单在真实运行中直接崩溃。
            for dead_attr in (r"\.detect\b", r"\.deploy_declared\b"):
                self.assertNotRegex(
                    text, dead_attr,
                    f"{py.relative_to(root)} still reads the retired attribute {dead_attr}",
                )

        # 4. Contract line: declaration-only units keep their install path.
        self.assertIn("declaration-only", plugin_model)

        # 5. Test tree mirrors the source tree.
        tests = root / "tests"
        for sub in ("kernel", "deploy", "pkg", "state", "desktop", "installer",
                    "tools"):
            self.assertTrue((tests / sub).is_dir(), f"tests/{sub}")

    def test_cli_commands_documented_in_operation_map(self):
        """Ensure all CLI commands in cli.py COMMANDS are documented in docs/reference/operation-map.md."""
        from laxland.cli import COMMANDS

        op_map = (self.docs_dir / "reference" / "operation-map.md").read_text(encoding="utf-8")
        for cmd in COMMANDS:
            if cmd in ("-h", "--help"):
                continue
            self.assertIn(
                f"`{cmd}",
                op_map,
                f"CLI command '{cmd}' is implemented in cli.py but missing from docs/reference/operation-map.md",
            )

    # ------------------------------------------------------------------
    # README integrity gates
    # ------------------------------------------------------------------

    def test_human_docs_and_readme_links_resolve(self):
        """Relative links in READMEs must resolve to existing files."""
        doc_files = [
            self.root_dir / "README.md",
            self.root_dir / "README.zh-CN.md",
        ]

        for doc in doc_files:
            text = doc.read_text(encoding="utf-8")
            for link in self._relative_links(text):
                target = (doc.parent / link).resolve()
                self.assertTrue(
                    target.exists(),
                    f"Broken relative link in {doc.relative_to(self.root_dir)}: {link}",
                )

    def test_readme_no_stale_upstream_wiki_links(self):
        """READMEs must not point at the retired upstream GitHub Wiki."""
        for readme in (self.root_dir / "README.md", self.root_dir / "README.zh-CN.md"):
            content = readme.read_text(encoding="utf-8")
            self.assertNotIn(
                "ech678/Nyxuri/wiki",
                content,
                f"{readme.name} still links to retired upstream GitHub Wiki",
            )

    def test_docs_banned_dissolved_paths(self):
        """READMEs and plugin READMEs must not reference dissolved paths."""
        banned = ("configs/", "assets/wallpapers", "template_registry", "modules/gtktheme")
        doc_files = [
            self.root_dir / "README.md",
            self.root_dir / "README.zh-CN.md",
            self.root_dir / "plugins" / "noctalia" / "README.md",
        ]

        for doc in doc_files:
            text = doc.read_text(encoding="utf-8")
            for fragment in banned:
                self.assertNotIn(
                    fragment,
                    text,
                    f"{doc.relative_to(self.root_dir)} still references dissolved path: {fragment}",
                )

    def test_cli_help_no_retired_commands(self):
        """CLI help in translations.toml must not advertise retired commands."""
        import tomllib

        data = tomllib.loads(
            (self.root_dir / "laxland" / "translations.toml").read_text(encoding="utf-8")
        )
        cli_help = data.get("cli_help", {})
        retired = (
            "laxland purge",
            "laxland apps",
            "laxland wallpapers",
            "laxland report",
            "  purge ",
            "  apps ",
            "  wallpapers ",
            "  report ",
        )

        for lang in ("zh", "en"):
            help_text = cli_help.get(lang, "")
            for cmd in retired:
                self.assertNotIn(
                    cmd,
                    help_text,
                    f"cli_help[{lang}] contains retired command reference: '{cmd}'",
                )

    def test_documented_forms_contract(self):
        """Whole-axis forms and slot axes must adhere to the documented contract."""
        from laxland.deploy.forms import collect_forms
        from laxland.deploy.forms import list_slots
        from tests.utils import TempEnv

        with TempEnv():
            kitty_forms = [name for name, _, _ in collect_forms("kitty")]
            self.assertIn("default", kitty_forms)
            self.assertIn("transparent", kitty_forms)

            niri_forms = [name for name, _, _ in collect_forms("niri")]
            self.assertEqual(niri_forms, ["default"])

            slots = list_slots("niri")
            self.assertIn("glow", slots)
            self.assertIn("effects", slots)
            self.assertEqual(
                set(slots["glow"]["variants"]),
                {"default", "glow", "glow-material-you"},
            )
            self.assertEqual(
                set(slots["effects"]["variants"]),
                {"default", "xray-blur"},
            )


if __name__ == "__main__":
    unittest.main()
