"""Noctalia form switches replace the bar without rewriting personal configuration."""

import hashlib
import tomllib
import unittest
from contextlib import redirect_stdout
from io import StringIO

from laxland.cli import COMMANDS
from laxland.deploy.engine import audit_plugins, plugin_on
from laxland.deploy.forms import collect_forms
from laxland.state.store import get_plugin
from tests.utils import TempEnv


BAR = "zz-laxbar.toml"


class TestNoctaliaForm(unittest.TestCase):
    def test_official_form_is_one_bar_overlay(self):
        with TempEnv() as ctx:
            root = ctx.env.plugins_src / "noctalia"
            variant = root / "__forms__" / "laxbar"
            self.assertIn(("laxbar", "official", False), collect_forms("noctalia"))
            self.assertEqual([p.name for p in variant.iterdir()], [BAR])
            self.assertEqual(tomllib.loads((root / BAR).read_text()),
                             {"bar": {"LaxBar": {"enabled": False}}})
            custom = tomllib.loads((variant / BAR).read_text())
            self.assertEqual(set(custom), {"bar", "widget"})
            self.assertEqual(custom["bar"]["order"], ["LaxBar"])
            laxbar = custom["bar"]["LaxBar"]
            self.assertTrue(laxbar["enabled"])
            self.assertFalse(custom["bar"]["bar"]["enabled"])
            self.assertEqual(laxbar["start"], ["launcher", "clock", "weather"])
            self.assertEqual(laxbar["center"], ["media", "group:g3", "group:g2", "group:quick"])
            self.assertEqual(laxbar["end"], ["group:g1", "group:devices"])
            groups = {g["id"]: g["members"] for g in laxbar["capsule_group"]}
            self.assertEqual(groups["quick"], ["wallpaper", "screenshot"])
            self.assertEqual(groups["g1"], ["notifications", "tray"])
            self.assertEqual(groups["g2"], ["active_window", "workspaces"])
            self.assertEqual(groups["g3"], ["control-center", "Laxpud"])
            self.assertEqual(custom["widget"]["Laxpud"], {"type": "text", "text": "Laxpud"})
            self.assertEqual(custom["widget"]["active_window"], {"display": "icon_only"})

    def test_use_preserves_unmanaged_base_without_claiming_it(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()):
            dest = ctx.env.config_dir / "noctalia"
            dest.mkdir()
            config = dest / "noctalia-config.toml"
            contents = '[shell]\nfont_family = "Personal Sans"\n[brightness]\nenable_ddcutil = true\n'
            config.write_text(contents)
            before = config.stat()
            for form in ("laxbar", "default"):
                self.assertEqual(COMMANDS["use"][0](["noctalia", form]), 0)
                self.assertEqual(set(p.name for p in dest.iterdir()), {config.name, BAR})
                self.assertEqual(config.read_text(), contents)
                self.assertEqual((config.stat().st_ino, config.stat().st_mtime_ns),
                                 (before.st_ino, before.st_mtime_ns))
                self.assertEqual(set(get_plugin("noctalia")["files"]), {BAR})
                self.assertEqual(get_plugin("noctalia")["state"], "disabled")

    def test_fresh_use_installs_inherited_base(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()):
            self.assertEqual(COMMANDS["use"][0](["noctalia", "laxbar"]), 0)
            dest = ctx.env.config_dir / "noctalia"
            self.assertTrue((dest / "noctalia-config.toml").is_file())
            self.assertTrue((dest / "tools" / "orbit-launcher.py").is_file())
            self.assertTrue(tomllib.loads((dest / BAR).read_text())["bar"]["LaxBar"]["enabled"])

    def test_use_round_trip_changes_only_bar(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()):
            self.assertTrue(all(step.ok for step in plugin_on("noctalia", config_only=True)))
            root = ctx.env.plugins_src / "noctalia"
            dest = ctx.env.config_dir / "noctalia"
            config = dest / "noctalia-config.toml"
            gui = dest / "settings.toml"
            gui.write_text('[bar.LaxBar]\nenabled = true\n')
            tool = dest / "tools" / "orbit-launcher.py"
            tool.write_text(tool.read_text() + "\n# local\n")

            def unchanged_files():
                return {p.relative_to(dest): (hashlib.sha256(p.read_bytes()).hexdigest(),
                                              p.stat().st_ino, p.stat().st_mtime_ns)
                        for p in dest.rglob("*") if p.is_file() and p != dest / BAR}

            before = unchanged_files()
            for form, src in (("laxbar", root / "__forms__" / "laxbar"), ("default", root)):
                with self.subTest(form=form):
                    self.assertEqual(COMMANDS["use"][0](["noctalia", form]), 0)
                    self.assertEqual((dest / BAR).read_bytes(), (src / BAR).read_bytes())
                    self.assertEqual(unchanged_files(), before)
                    self.assertEqual(audit_plugins("noctalia"), {"noctalia": "Synced"})
                    record = get_plugin("noctalia")
                    self.assertEqual(record["form"], form)
                    self.assertIn(BAR, record["files"])
                    self.assertNotIn(gui.name, record["files"])
                    self.assertNotIn("tools/orbit-launcher.py", record["files"])

                    bar = dest / BAR
                    previous = bar.stat()
                    self.assertEqual(COMMANDS["use"][0](["noctalia", form]), 0)
                    self.assertEqual((bar.stat().st_ino, bar.stat().st_mtime_ns),
                                     (previous.st_ino, previous.st_mtime_ns))
                    self.assertEqual(bar.read_bytes(), (src / BAR).read_bytes())
                    self.assertEqual(unchanged_files(), before)
                    self.assertEqual(get_plugin("noctalia"), record)
                    self.assertEqual(audit_plugins("noctalia"), {"noctalia": "Synced"})

                # Change GUI settings between switches, including hardware-specific values.
                if form == "laxbar":
                    edited = config.read_text().replace('"Noto Sans CJK SC"', '"Personal Sans"')
                    edited = edited.replace('source = "wallpaper"', 'source = "static"')
                    edited = edited.replace(str(ctx.home / "Pictures" / "Wallpapers"), "/media/my-gallery")
                    edited = edited.replace("enable_ddcutil = false", "enable_ddcutil = true")
                    edited = edited.replace('builtin_ids = ["kitty", "qt"]', 'builtin_ids = ["qt"]')
                    config.write_text(edited)
                    before = unchanged_files()

    def test_mpv_theme_dropin_renders_home_placeholder(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()):
            self.assertTrue(all(step.ok for step in plugin_on("noctalia", config_only=True)))
            dest = ctx.env.config_dir / "noctalia"
            dropin = dest / "zz-laxland-mpv.toml"
            tmpl = dest / "templates" / "mpv-uosc-theme.conf"
            self.assertTrue(tmpl.is_file())
            rendered = dropin.read_text(encoding="utf-8")
            self.assertNotIn("/home/user", rendered)
            parsed = tomllib.loads(rendered)["theme"]["templates"]["user"]["laxland_mpv_uosc"]
            self.assertEqual(parsed["input_path"], str(tmpl))
            self.assertEqual(parsed["output_path"], str(ctx.home / ".config/mpv/noctalia-theme.conf"))
