"""Tests for independent nautilus and mpv plugins, MIME coordination, and Noctalia drop-in."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import importlib.util
from io import StringIO
import os
from pathlib import Path
import py_compile
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

from laxland.deploy import manifest
from laxland.deploy.engine import plugin_off, plugin_on
from laxland.system.platform import resolve_requirements
from tests.utils import TempEnv

REPO_ROOT = Path(__file__).resolve().parents[2]
PLUGINS = REPO_ROOT / "plugins"
VIDEO_MIMES = (
    "video/mp4",
    "video/x-matroska",
    "video/webm",
    "video/x-msvideo",
    "video/quicktime",
    "video/mpeg",
    "video/x-flv",
    "video/ogg",
    "video/mp2t",
    "video/x-m4v",
    "video/3gpp",
)


def _load_module(name: str, path: Path):
    prev_dont_write = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.dont_write_bytecode = prev_dont_write


def _parse_default_apps(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    in_section = False
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_section = stripped == "[Default Applications]"
            continue
        if in_section and stripped and not stripped.startswith(("#", ";")) and "=" in line:
            k, v = line.split("=", 1)
            entries[k.strip()] = v.strip()
    return entries


class TestNautilusMpvManifests(unittest.TestCase):
    def test_nautilus_manifest_and_platforms(self):
        with TempEnv():
            m = manifest.load_manifest_for("nautilus")
            self.assertEqual(m.id, "nautilus")
            self.assertTrue(m.is_optional)
            self.assertTrue(m.is_merge)
            self.assertEqual(m.category, "system")
            self.assertEqual(m.target, "~/.local/share/nautilus-python/extensions")
            self.assertEqual(m.post_install, "activate")
            self.assertEqual(m.post_remove, "deactivate")
            self.assertTrue(m.descriptions.get("zh") and m.descriptions.get("en"))

            arch = resolve_requirements(m, "arch")
            ubuntu = resolve_requirements(m, "ubuntu")
            fedora = resolve_requirements(m, "fedora")
            self.assertEqual(arch.packages_repo, ["nautilus", "python-nautilus", "ffmpegthumbnailer"])
            self.assertEqual(ubuntu.packages_repo, ["nautilus", "python3-nautilus", "ffmpegthumbnailer"])
            self.assertEqual(fedora.packages_repo, ["nautilus", "nautilus-python", "ffmpegthumbnailer"])

    def test_mpv_manifest_and_platforms(self):
        with TempEnv():
            m = manifest.load_manifest_for("mpv")
            self.assertEqual(m.id, "mpv")
            self.assertTrue(m.is_optional)
            self.assertTrue(m.is_atomic)
            self.assertEqual(m.category, "system")
            self.assertEqual(m.target, "mpv")
            self.assertEqual(m.preserve, ["memo-history.log", "noctalia-theme.conf"])
            self.assertEqual(m.post_install, "activate")
            self.assertEqual(m.post_remove, "deactivate")
            self.assertTrue(m.descriptions.get("zh") and m.descriptions.get("en"))

            for plat in ("arch", "ubuntu", "fedora"):
                req = resolve_requirements(m, plat)
                self.assertTrue(req.supported, plat)
                self.assertEqual(req.packages_repo, ["mpv", "mpv-mpris"], plat)

    def test_portal_detached_and_noctalia_neutralized(self):
        with TempEnv():
            portal = manifest.load_manifest_for("xdg-desktop-portal")
            self.assertNotIn("nautilus", portal.platforms["fedora"]["packages"])

            old_dropin = PLUGINS / "noctalia" / "zz-laxpud-mpv.toml"
            new_dropin = PLUGINS / "noctalia" / "zz-laxland-mpv.toml"
            self.assertFalse(old_dropin.exists())
            self.assertTrue(new_dropin.is_file())
            parsed = tomllib.loads(new_dropin.read_text(encoding="utf-8"))
            user_tmpls = parsed["theme"]["templates"]["user"]
            self.assertIn("laxland_mpv_uosc", user_tmpls)
            self.assertNotIn("laxpud_mpv_uosc", user_tmpls)
            self.assertEqual(
                user_tmpls["laxland_mpv_uosc"]["input_path"],
                "/home/user/.config/noctalia/templates/mpv-uosc-theme.conf",
            )
            self.assertEqual(
                user_tmpls["laxland_mpv_uosc"]["output_path"],
                "/home/user/.config/mpv/noctalia-theme.conf",
            )

    def test_mpv_blueprint_hygiene_and_no_bloat(self):
        mpv_root = PLUGINS / "mpv"
        self.assertFalse((mpv_root / "memo-history.log").exists())
        self.assertFalse((mpv_root / "noctalia-theme.conf").exists())
        self.assertFalse((mpv_root / "scripts" / "uosc" / "bin").exists())
        self.assertTrue((mpv_root / "mpv.conf").is_file())
        self.assertTrue((mpv_root / "__custom__.conf").is_file())
        self.assertTrue((mpv_root / "input.conf").is_file())
        self.assertTrue((mpv_root / "fonts" / "uosc_icons.otf").is_file())
        self.assertTrue((mpv_root / "script-opts" / "uosc.conf").is_file())
        self.assertTrue((mpv_root / "scripts" / "uosc" / "main.lua").is_file())

        conf_text = (mpv_root / "mpv.conf").read_text(encoding="utf-8")
        self.assertIn("include=~~/noctalia-theme.conf", conf_text)
        self.assertIn("include=~~/__custom__.conf", conf_text)
        self.assertNotIn("Ubuntu Sans", conf_text)

        for root in (PLUGINS / "nautilus", PLUGINS / "mpv"):
            for path in root.rglob("*"):
                self.assertFalse(path.is_symlink(), f"Symlink forbidden in blueprint: {path}")

    def test_python_sources_compile_and_hooks_executable(self):
        py_files = [
            PLUGINS / "nautilus" / "laxland_open_terminal.py",
            PLUGINS / "nautilus" / "laxland_copy_path.py",
            PLUGINS / "nautilus" / "hooks" / "activate",
            PLUGINS / "nautilus" / "hooks" / "deactivate",
            PLUGINS / "nautilus" / "hooks" / "mime_state.py",
            PLUGINS / "nautilus" / "hooks" / "templates_state.py",
            PLUGINS / "mpv" / "hooks" / "activate",
            PLUGINS / "mpv" / "hooks" / "deactivate",
            PLUGINS / "mpv" / "hooks" / "mime_state.py",
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            for idx, src in enumerate(py_files):
                self.assertTrue(src.is_file(), str(src))
                py_compile.compile(str(src), cfile=str(Path(tmpdir) / f"m{idx}.pyc"), doraise=True)

        for hook in (
            PLUGINS / "nautilus" / "hooks" / "activate",
            PLUGINS / "nautilus" / "hooks" / "deactivate",
            PLUGINS / "mpv" / "hooks" / "activate",
            PLUGINS / "mpv" / "hooks" / "deactivate",
        ):
            self.assertTrue(os.access(hook, os.X_OK), f"Hook not executable: {hook}")


class TestNautilusOpenTerminalExtension(unittest.TestCase):
    def setUp(self):
        self.mod = _load_module(
            "laxland_open_terminal_under_test",
            PLUGINS / "nautilus" / "laxland_open_terminal.py",
        )

    def test_terminal_resolution_priority(self):
        bins = {
            "alacritty": "/usr/bin/alacritty",
            "kitty": "/usr/bin/kitty",
            "ghostty": "/usr/bin/ghostty",
            "xdg-terminal-exec": "/usr/bin/xdg-terminal-exec",
        }
        which = lambda cmd: bins.get(cmd)

        self.assertEqual(
            self.mod.resolve_terminal_command("/tmp/work", env={"TERMINAL": "alacritty"}, which=which),
            ["/usr/bin/alacritty"],
        )
        self.assertEqual(
            self.mod.resolve_terminal_command("/tmp/work", env={"TERMINAL": "kitty"}, which=which),
            ["/usr/bin/kitty", "--directory", "/tmp/work"],
        )
        self.assertEqual(
            self.mod.resolve_terminal_command("/tmp/work", env={"TERMINAL": "ghostty"}, which=which),
            ["/usr/bin/ghostty", "--working-directory=/tmp/work"],
        )
        # Missing $TERMINAL binary falls back to kitty -> ghostty -> xdg-terminal-exec.
        self.assertEqual(
            self.mod.resolve_terminal_command("/tmp/work", env={"TERMINAL": "missing-term"}, which=which),
            ["/usr/bin/kitty", "--directory", "/tmp/work"],
        )
        self.assertEqual(
            self.mod.resolve_terminal_command(
                "/tmp/work", env={}, which=lambda cmd: {"ghostty": "/usr/bin/ghostty"}.get(cmd)
            ),
            ["/usr/bin/ghostty", "--working-directory=/tmp/work"],
        )
        self.assertEqual(
            self.mod.resolve_terminal_command(
                "/tmp/work",
                env={},
                which=lambda cmd: {"xdg-terminal-exec": "/usr/bin/xdg-terminal-exec"}.get(cmd),
            ),
            ["/usr/bin/xdg-terminal-exec"],
        )
        self.assertIsNone(self.mod.resolve_terminal_command("/tmp/work", env={}, which=lambda _: None))

    def test_launch_terminal_detached_with_exact_argv(self):
        calls = []

        def fake_popen(argv, **kwargs):
            calls.append((argv, kwargs))
            return object()

        with tempfile.TemporaryDirectory() as tmpdir:
            ok = self.mod.launch_terminal(
                tmpdir,
                env={},
                which=lambda cmd: "/usr/bin/kitty" if cmd == "kitty" else None,
                popen=fake_popen,
            )
            self.assertTrue(ok)
            self.assertEqual(len(calls), 1)
            argv, kwargs = calls[0]
            self.assertEqual(argv, ["/usr/bin/kitty", "--directory", tmpdir])
            self.assertEqual(kwargs["cwd"], tmpdir)
            self.assertTrue(kwargs["start_new_session"])
            self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
            self.assertEqual(kwargs["stdout"], subprocess.DEVNULL)
            self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)

            self.assertFalse(self.mod.launch_terminal(str(Path(tmpdir) / "nope"), popen=fake_popen))

    def test_menu_label_and_file_info_resolution(self):
        kitty_which = lambda cmd: "/usr/bin/kitty" if cmd == "kitty" else None
        ghostty_which = lambda cmd: "/usr/bin/ghostty" if cmd == "ghostty" else None
        xdg_which = lambda cmd: "/usr/bin/xdg-terminal-exec" if cmd == "xdg-terminal-exec" else None
        none_which = lambda _cmd: None
        multi_which = lambda cmd: {
            "alacritty": "/usr/bin/alacritty",
            "wezterm": "/usr/bin/wezterm",
            "foot": "/usr/bin/foot",
            "konsole": "/usr/bin/konsole",
            "gnome-terminal": "/usr/bin/gnome-terminal",
            "my-custom_term": "/usr/local/bin/my-custom_term",
            "kitty": "/usr/bin/kitty",
        }.get(cmd)

        # Default kitty resolution (zh & en)
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8"}, which=kitty_which),
            ("在 Kitty 中打开", "在此目录中打开 Kitty"),
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8"}, which=kitty_which),
            ("Open in Kitty", "Open Kitty in this directory"),
        )

        # Fallback ghostty resolution (zh & en)
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8"}, which=ghostty_which),
            ("在 Ghostty 中打开", "在此目录中打开 Ghostty"),
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8"}, which=ghostty_which),
            ("Open in Ghostty", "Open Ghostty in this directory"),
        )

        # Explicit $TERMINAL known mappings & custom title-cased binary
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8", "TERMINAL": "alacritty"}, which=multi_which)[0],
            "在 Alacritty 中打开",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8", "TERMINAL": "wezterm"}, which=multi_which)[0],
            "Open in WezTerm",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8", "TERMINAL": "gnome-terminal"}, which=multi_which)[0],
            "在 GNOME Terminal 中打开",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8", "TERMINAL": "foot"}, which=multi_which)[0],
            "Open in Foot",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8", "TERMINAL": "konsole"}, which=multi_which)[0],
            "Open in Konsole",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8", "TERMINAL": "my-custom_term --flag"}, which=multi_which)[0],
            "Open in My Custom Term",
        )

        # Generic fallback only for xdg-terminal-exec or when no terminal is found
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8"}, which=xdg_which),
            ("在终端中打开", "在此目录中打开终端"),
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8"}, which=xdg_which),
            ("Open in Terminal", "Open a terminal in this directory"),
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "zh_CN.UTF-8"}, which=none_which)[0],
            "在终端中打开",
        )
        self.assertEqual(
            self.mod.menu_label({"LANG": "en_US.UTF-8"}, which=none_which)[0],
            "Open in Terminal",
        )

        class _Loc:
            def __init__(self, path):
                self._path = path

            def get_path(self):
                return self._path

        class _Info:
            def __init__(self, scheme, is_dir, path, uri=""):
                self._scheme = scheme
                self._is_dir = is_dir
                self._path = path
                self._uri = uri

            def get_uri_scheme(self):
                return self._scheme

            def is_directory(self):
                return self._is_dir

            def get_location(self):
                return _Loc(self._path) if self._path is not None else None

            def get_uri(self):
                return self._uri

        with tempfile.TemporaryDirectory() as tmpdir:
            self.assertEqual(self.mod.directory_from_file_info(_Info("file", True, tmpdir)), tmpdir)
            self.assertEqual(
                self.mod.directory_from_file_info(_Info("file", True, None, f"file://{tmpdir}")),
                tmpdir,
            )
            self.assertIsNone(self.mod.directory_from_file_info(_Info("file", False, tmpdir)))
            self.assertIsNone(self.mod.directory_from_file_info(_Info("sftp", True, tmpdir)))

    def test_nautilus_4_and_3_menu_provider_signatures(self):
        import types

        class _FakeMenuItem:
            def __init__(self, *, name, label, tip, icon):
                self.name = name
                self.label = label
                self.tip = tip
                self.icon = icon
                self.callbacks = []

            def connect(self, signal, fn, *args):
                self.callbacks.append((signal, fn, args))

        class _GObjectBase:
            pass

        class _MenuProviderBase:
            pass

        fake_gobject = types.SimpleNamespace(GObject=_GObjectBase)
        fake_nautilus = types.SimpleNamespace(MenuProvider=_MenuProviderBase, MenuItem=_FakeMenuItem)
        fake_repo = types.ModuleType("gi.repository")
        fake_repo.GObject = fake_gobject
        fake_repo.Nautilus = fake_nautilus
        fake_gi = types.ModuleType("gi")
        fake_gi.require_version = lambda _ns, _ver: None
        fake_gi.repository = fake_repo

        with patch.dict(sys.modules, {"gi": fake_gi, "gi.repository": fake_repo}):
            mod = _load_module(
                "laxland_open_terminal_with_fake_gi",
                PLUGINS / "nautilus" / "laxland_open_terminal.py",
            )

        ext = mod.LaxlandOpenTerminalExtension()

        class _Loc:
            def __init__(self, path):
                self._path = path

            def get_path(self):
                return self._path

        class _Info:
            def __init__(self, path, is_dir=True):
                self._path = path
                self._is_dir = is_dir

            def get_uri_scheme(self):
                return "file"

            def is_directory(self):
                return self._is_dir

            def get_location(self):
                return _Loc(self._path)

            def get_uri(self):
                return f"file://{self._path}"

        with tempfile.TemporaryDirectory() as tmpdir:
            folder = _Info(tmpdir, True)
            regular_file = _Info(tmpdir, False)
            # Nautilus 4 API: single arg (files,) and (current_folder,)
            items_v4 = ext.get_file_items([folder])
            bg_v4 = ext.get_background_items(folder)
            self.assertEqual(len(items_v4), 1)
            self.assertEqual(items_v4[0].name, "LaxlandOpenTerminal::open_folder")
            self.assertEqual(items_v4[0].icon, "utilities-terminal")
            self.assertEqual(len(bg_v4), 1)
            self.assertEqual(bg_v4[0].name, "LaxlandOpenTerminal::open_background")
            # Nautilus 3 API: two args (window, files) and (window, current_folder)
            items_v3 = ext.get_file_items(None, [folder])
            bg_v3 = ext.get_background_items(None, folder)
            self.assertEqual(len(items_v3), 1)
            self.assertEqual(len(bg_v3), 1)
            # Activation signal triggers launch_terminal with the target directory.
            with patch.object(mod, "launch_terminal", return_value=True) as mock_launch:
                signal, fn, args = items_v4[0].callbacks[0]
                self.assertEqual(signal, "activate")
                fn(items_v4[0], *args)
                mock_launch.assert_called_once_with(tmpdir)
            # Multiple selections or non-directory must produce no item.
            self.assertEqual(ext.get_file_items([folder, folder]), [])
            self.assertEqual(ext.get_file_items([regular_file]), [])


class TestNautilusCopyPathExtension(unittest.TestCase):
    def setUp(self):
        self.mod = _load_module(
            "laxland_copy_path_under_test",
            PLUGINS / "nautilus" / "laxland_copy_path.py",
        )

    def test_clipboard_command_resolution_order(self):
        bins = {
            "wl-copy": "/usr/bin/wl-copy",
            "xclip": "/usr/bin/xclip",
            "xsel": "/usr/bin/xsel",
        }
        which = lambda cmd: bins.get(cmd)

        self.assertEqual(
            self.mod.resolve_clipboard_commands(env={"WAYLAND_DISPLAY": "wayland-1"}, which=which),
            [
                ["/usr/bin/wl-copy"],
                ["/usr/bin/xclip", "-selection", "clipboard"],
                ["/usr/bin/xsel", "--clipboard", "--input"],
            ],
        )
        self.assertEqual(
            self.mod.resolve_clipboard_commands(
                env={"DISPLAY": ":0", "WAYLAND_DISPLAY": "wayland-1"}, which=which
            ),
            [
                ["/usr/bin/wl-copy"],
                ["/usr/bin/xclip", "-selection", "clipboard"],
                ["/usr/bin/xsel", "--clipboard", "--input"],
            ],
        )
        self.assertEqual(
            self.mod.resolve_clipboard_commands(env={"DISPLAY": ":0"}, which=which),
            [
                ["/usr/bin/xclip", "-selection", "clipboard"],
                ["/usr/bin/xsel", "--clipboard", "--input"],
                ["/usr/bin/wl-copy"],
            ],
        )
        self.assertEqual(
            self.mod.resolve_clipboard_commands(env={}, which=lambda _cmd: None),
            [],
        )

    def test_copy_text_and_paths_with_fallbacks(self):
        calls = []

        class _FakeProc:
            def __init__(self, argv, *, returncode=0, raise_timeout=False):
                self.argv = argv
                self.returncode = returncode
                self.raise_timeout = raise_timeout
                self.payload = None
                self.killed = False

            def communicate(self, data=None, timeout=None):
                if self.raise_timeout:
                    self.raise_timeout = False
                    raise subprocess.TimeoutExpired(self.argv, timeout)
                if data is not None:
                    self.payload = data
                return (b"", b"")

            def kill(self):
                self.killed = True

        # Exact argv, DEVNULL, start_new_session, UTF-8 payload, no trailing newline.
        def ok_popen(argv, **kwargs):
            proc = _FakeProc(argv, returncode=0)
            calls.append((argv, kwargs, proc))
            return proc

        gtk_called = []
        self.assertFalse(
            self.mod.copy_text_to_clipboard("", which=lambda _c: "/usr/bin/wl-copy", popen=ok_popen)
        )
        self.assertFalse(
            self.mod.copy_paths([], which=lambda _c: "/usr/bin/wl-copy", popen=ok_popen)
        )
        self.assertTrue(
            self.mod.copy_paths(
                ["/tmp/中文文件.txt"],
                env={"WAYLAND_DISPLAY": "wayland-1"},
                which=lambda c: "/usr/bin/wl-copy" if c == "wl-copy" else None,
                popen=ok_popen,
                gtk_fallback=lambda t: gtk_called.append(t) or True,
            )
        )
        self.assertEqual(len(calls), 1)
        argv, kwargs, proc = calls[0]
        self.assertEqual(argv, ["/usr/bin/wl-copy"])
        self.assertEqual(kwargs["stdin"], subprocess.PIPE)
        self.assertEqual(kwargs["stdout"], subprocess.DEVNULL)
        self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        self.assertTrue(kwargs["start_new_session"])
        self.assertEqual(proc.payload, "/tmp/中文文件.txt".encode("utf-8"))
        self.assertEqual(gtk_called, [])

        # Multi-selection joins with '\n' without trailing newline.
        calls.clear()
        self.assertTrue(
            self.mod.copy_paths(
                ["/tmp/a", "/tmp/b"],
                env={"WAYLAND_DISPLAY": "wayland-1"},
                which=lambda c: "/usr/bin/wl-copy" if c == "wl-copy" else None,
                popen=ok_popen,
                gtk_fallback=lambda _t: False,
            )
        )
        self.assertEqual(calls[0][2].payload, b"/tmp/a\n/tmp/b")

        # Falls back across non-zero exit, OSError, and TimeoutExpired to working CLI tool.
        bins = {
            "wl-copy": "/usr/bin/wl-copy",
            "xclip": "/usr/bin/xclip",
            "xsel": "/usr/bin/xsel",
        }
        attempts = []

        def flaky_popen(argv, **kwargs):
            attempts.append(argv[0])
            if argv[0] == "/usr/bin/wl-copy":
                return _FakeProc(argv, returncode=1)
            if argv[0] == "/usr/bin/xclip":
                raise OSError("exec failed")
            return _FakeProc(argv, returncode=0)

        self.assertTrue(
            self.mod.copy_text_to_clipboard(
                "/tmp/item",
                env={"WAYLAND_DISPLAY": "wayland-1"},
                which=lambda c: bins.get(c),
                popen=flaky_popen,
                gtk_fallback=lambda _t: False,
            )
        )
        self.assertEqual(attempts, ["/usr/bin/wl-copy", "/usr/bin/xclip", "/usr/bin/xsel"])

        # Timeout kills child and falls back to GTK when all CLI tools fail.
        timed_out_procs = []

        def timeout_popen(argv, **kwargs):
            proc = _FakeProc(argv, returncode=1, raise_timeout=True)
            timed_out_procs.append(proc)
            return proc

        self.assertTrue(
            self.mod.copy_text_to_clipboard(
                "/tmp/fallback",
                env={"WAYLAND_DISPLAY": "wayland-1"},
                which=lambda c: "/usr/bin/wl-copy" if c == "wl-copy" else None,
                popen=timeout_popen,
                gtk_fallback=lambda t: gtk_called.append(t) or True,
            )
        )
        self.assertTrue(timed_out_procs[0].killed)
        self.assertEqual(gtk_called, ["/tmp/fallback"])

    def test_menu_label_and_path_extraction(self):
        self.assertEqual(
            self.mod.menu_label(1, env={"LANG": "zh_CN.UTF-8"}),
            ("复制路径", "复制绝对路径"),
        )
        self.assertEqual(
            self.mod.menu_label(3, env={"LANG": "zh_CN.UTF-8"}),
            ("复制路径", "复制 3 项的绝对路径"),
        )
        self.assertEqual(
            self.mod.menu_label(1, is_background=True, env={"LANG": "zh_CN.UTF-8"}),
            ("复制当前目录路径", "复制当前目录的绝对路径"),
        )
        self.assertEqual(
            self.mod.menu_label(1, env={"LANG": "en_US.UTF-8"}),
            ("Copy Path", "Copy absolute path"),
        )
        self.assertEqual(
            self.mod.menu_label(2, env={"LANG": "en_US.UTF-8"}),
            ("Copy Paths", "Copy absolute paths of 2 items"),
        )
        self.assertEqual(
            self.mod.menu_label(1, is_background=True, env={"LANG": "en_US.UTF-8"}),
            ("Copy Directory Path", "Copy the absolute path of this directory"),
        )

        class _Loc:
            def __init__(self, path):
                self._path = path

            def get_path(self):
                return self._path

        class _Info:
            def __init__(self, scheme, path, uri=""):
                self._scheme = scheme
                self._path = path
                self._uri = uri

            def get_uri_scheme(self):
                return self._scheme

            def get_location(self):
                return _Loc(self._path) if self._path is not None else None

            def get_uri(self):
                return self._uri

        infos = [
            _Info("file", "/tmp/plain-file.txt"),
            _Info("file", "/tmp/some-dir"),
            _Info("file", None, "file:///tmp/%E4%B8%AD%E6%96%87%20file.md"),
            _Info("sftp", "/remote/path"),
            _Info("trash", None, "trash:///deleted"),
            _Info("file", None, ""),
        ]
        self.assertEqual(
            self.mod.paths_from_file_infos(infos),
            ["/tmp/plain-file.txt", "/tmp/some-dir", "/tmp/中文 file.md"],
        )
        self.assertIsNone(self.mod.path_from_file_info(None))

    def test_nautilus_4_and_3_menu_provider_signatures(self):
        import types

        class _FakeMenuItem:
            def __init__(self, *, name, label, tip, icon):
                self.name = name
                self.label = label
                self.tip = tip
                self.icon = icon
                self.callbacks = []

            def connect(self, signal, fn, *args):
                self.callbacks.append((signal, fn, args))

        class _GObjectBase:
            pass

        class _MenuProviderBase:
            pass

        fake_gobject = types.SimpleNamespace(GObject=_GObjectBase)
        fake_nautilus = types.SimpleNamespace(MenuProvider=_MenuProviderBase, MenuItem=_FakeMenuItem)
        fake_repo = types.ModuleType("gi.repository")
        fake_repo.GObject = fake_gobject
        fake_repo.Nautilus = fake_nautilus
        fake_gi = types.ModuleType("gi")
        fake_gi.require_version = lambda _ns, _ver: None
        fake_gi.repository = fake_repo

        with patch.dict(sys.modules, {"gi": fake_gi, "gi.repository": fake_repo}):
            mod = _load_module(
                "laxland_copy_path_with_fake_gi",
                PLUGINS / "nautilus" / "laxland_copy_path.py",
            )

        ext = mod.LaxlandCopyPathExtension()

        class _Loc:
            def __init__(self, path):
                self._path = path

            def get_path(self):
                return self._path

        class _Info:
            def __init__(self, path, scheme="file"):
                self._path = path
                self._scheme = scheme

            def get_uri_scheme(self):
                return self._scheme

            def get_location(self):
                return _Loc(self._path)

            def get_uri(self):
                return f"{self._scheme}://{self._path}"

        f1 = _Info("/tmp/alpha.txt")
        f2 = _Info("/tmp/beta")
        remote = _Info("/remote/file", scheme="sftp")

        # Nautilus 4 API: single arg (files,) and (current_folder,)
        items_v4 = ext.get_file_items([f1, f2])
        bg_v4 = ext.get_background_items(f2)
        self.assertEqual(len(items_v4), 1)
        self.assertEqual(items_v4[0].name, "LaxlandCopyPath::copy_paths")
        self.assertEqual(items_v4[0].icon, "edit-copy")
        self.assertEqual(len(bg_v4), 1)
        self.assertEqual(bg_v4[0].name, "LaxlandCopyPath::copy_background")
        self.assertEqual(bg_v4[0].icon, "edit-copy")

        # Nautilus 3 API: two args (window, files) and (window, current_folder)
        items_v3 = ext.get_file_items(None, [f1])
        bg_v3 = ext.get_background_items(None, f2)
        self.assertEqual(len(items_v3), 1)
        self.assertEqual(len(bg_v3), 1)

        # Activation triggers copy_paths with exact paths.
        with patch.object(mod, "copy_paths", return_value=True) as mock_copy:
            signal, fn, args = items_v4[0].callbacks[0]
            self.assertEqual(signal, "activate")
            fn(items_v4[0], *args)
            mock_copy.assert_called_once_with(["/tmp/alpha.txt", "/tmp/beta"])

        with patch.object(mod, "copy_paths", return_value=True) as mock_copy:
            signal, fn, args = bg_v4[0].callbacks[0]
            self.assertEqual(signal, "activate")
            fn(bg_v4[0], *args)
            mock_copy.assert_called_once_with(["/tmp/beta"])

        # Non-local items yield no menu entry.
        self.assertEqual(ext.get_file_items([remote]), [])
        self.assertEqual(ext.get_background_items(remote), [])


class TestNautilusMpvLifecycleAndMime(unittest.TestCase):
    def test_nautilus_deploy_preserves_other_extensions_and_cleanly_removes(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            ext_dir = ctx.home / ".local/share/nautilus-python/extensions"
            ext_dir.mkdir(parents=True, exist_ok=True)
            other_ext = ext_dir / "user_custom_ext.py"
            other_ext.write_text("# user extension\n", encoding="utf-8")

            steps = plugin_on("nautilus")
            self.assertTrue(all(s.ok for s in steps), steps)

            installed = ext_dir / "laxland_open_terminal.py"
            installed_copy = ext_dir / "laxland_copy_path.py"
            self.assertTrue(installed.is_file())
            self.assertFalse(installed.is_symlink())
            self.assertTrue(installed_copy.is_file())
            self.assertFalse(installed_copy.is_symlink())
            self.assertTrue(other_ext.is_file())

            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"
            self.assertTrue(mimeapps.is_file())
            self.assertEqual(
                _parse_default_apps(mimeapps),
                {"inode/directory": "org.gnome.Nautilus.desktop;"},
            )
            self.assertTrue((ctx.env.state_dir / "mime" / "nautilus.json").is_file())

            off_steps = plugin_off("nautilus")
            self.assertTrue(all(s.ok for s in off_steps), off_steps)
            self.assertFalse(installed.exists())
            self.assertFalse(installed_copy.exists())
            self.assertTrue(other_ext.is_file())
            self.assertFalse(mimeapps.exists())
            self.assertFalse((ctx.env.state_dir / "mime" / "nautilus.json").exists())

    def test_mpv_deploy_preserve_dunder_vault_and_remove(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            steps = plugin_on("mpv")
            self.assertTrue(all(s.ok for s in steps), steps)

            dest = ctx.env.config_dir / "mpv"
            self.assertTrue((dest / "mpv.conf").is_file())
            self.assertTrue((dest / "__custom__.conf").is_file())
            self.assertTrue((dest / "scripts" / "uosc" / "main.lua").is_file())
            self.assertFalse((dest / "scripts" / "uosc" / "bin").exists())
            for p in dest.rglob("*"):
                self.assertFalse(p.is_symlink(), f"Deployed symlink forbidden: {p}")

            # Simulate user overrides & runtime/generated preserved files.
            custom = dest / "__custom__.conf"
            custom.write_text("osd-font='Custom Sans'\n", encoding="utf-8")
            history = dest / "memo-history.log"
            history.write_text("1700000000 /tmp/sample.mkv\n", encoding="utf-8")
            theme = dest / "noctalia-theme.conf"
            theme.write_text("script-opts-append=uosc-color=foreground=ffffff\n", encoding="utf-8")

            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"
            entries = _parse_default_apps(mimeapps)
            for mime in VIDEO_MIMES:
                self.assertEqual(entries.get(mime), "mpv.desktop;", mime)

            # Force re-deploy must preserve __custom__.conf + manifest preserve files.
            refresh_steps = plugin_on("mpv", force=True)
            self.assertTrue(all(s.ok for s in refresh_steps), refresh_steps)
            self.assertEqual(custom.read_text(encoding="utf-8"), "osd-font='Custom Sans'\n")
            self.assertEqual(history.read_text(encoding="utf-8"), "1700000000 /tmp/sample.mkv\n")
            self.assertEqual(
                theme.read_text(encoding="utf-8"),
                "script-opts-append=uosc-color=foreground=ffffff\n",
            )

            # Disable archives user/preserved files into vault, wipes living area & MIME keys.
            off_steps = plugin_off("mpv")
            self.assertTrue(all(s.ok for s in off_steps), off_steps)
            self.assertFalse(dest.exists())
            self.assertFalse(mimeapps.exists())
            vault = ctx.env.state_dir / "vault" / "mpv"
            self.assertTrue((vault / "__custom__.conf").is_file())
            self.assertTrue((vault / "memo-history.log").is_file())
            self.assertTrue((vault / "noctalia-theme.conf").is_file())

            # Re-enable restores archived files from vault.
            re_on = plugin_on("mpv")
            self.assertTrue(all(s.ok for s in re_on), re_on)
            self.assertEqual(custom.read_text(encoding="utf-8"), "osd-font='Custom Sans'\n")
            self.assertEqual(history.read_text(encoding="utf-8"), "1700000000 /tmp/sample.mkv\n")
            self.assertEqual(
                theme.read_text(encoding="utf-8"),
                "script-opts-append=uosc-color=foreground=ffffff\n",
            )

    def test_mime_coexistence_clean_system(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"

            self.assertTrue(all(s.ok for s in plugin_on("nautilus")))
            self.assertTrue(all(s.ok for s in plugin_on("mpv")))
            entries = _parse_default_apps(mimeapps)
            self.assertEqual(entries["inode/directory"], "org.gnome.Nautilus.desktop;")
            for mime in VIDEO_MIMES:
                self.assertEqual(entries[mime], "mpv.desktop;")

            # Disabling nautilus removes only inode/directory; mpv's 11 keys survive.
            self.assertTrue(all(s.ok for s in plugin_off("nautilus")))
            self.assertTrue(mimeapps.is_file())
            entries = _parse_default_apps(mimeapps)
            self.assertNotIn("inode/directory", entries)
            for mime in VIDEO_MIMES:
                self.assertEqual(entries[mime], "mpv.desktop;")

            # Disabling mpv removes its 11 keys and deletes the now-empty file.
            self.assertTrue(all(s.ok for s in plugin_off("mpv")))
            self.assertFalse(mimeapps.exists())

    def test_mime_coexistence_preserves_user_keys_prior_values_and_other_sections(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"
            mimeapps.write_text(
                "# Personal MIME overrides\n"
                "[Default Applications]\n"
                "text/plain=org.gnome.TextEditor.desktop;\n"
                "inode/directory=thunar.desktop;\n"
                "\n"
                "[Added Associations]\n"
                "video/mp4=vlc.desktop;\n",
                encoding="utf-8",
            )

            self.assertTrue(all(s.ok for s in plugin_on("nautilus")))
            # Idempotent second activation must not lose the original prior value.
            self.assertTrue(all(s.ok for s in plugin_on("nautilus")))
            self.assertTrue(all(s.ok for s in plugin_on("mpv")))

            entries = _parse_default_apps(mimeapps)
            self.assertEqual(entries["text/plain"], "org.gnome.TextEditor.desktop;")
            self.assertEqual(entries["inode/directory"], "org.gnome.Nautilus.desktop;")
            for mime in VIDEO_MIMES:
                self.assertEqual(entries[mime], "mpv.desktop;")

            # Disable nautilus -> restores thunar.desktop;, preserves mpv & user entries.
            self.assertTrue(all(s.ok for s in plugin_off("nautilus")))
            entries = _parse_default_apps(mimeapps)
            self.assertEqual(entries["inode/directory"], "thunar.desktop;")
            self.assertEqual(entries["text/plain"], "org.gnome.TextEditor.desktop;")
            for mime in VIDEO_MIMES:
                self.assertEqual(entries[mime], "mpv.desktop;")

            # Disable mpv -> removes video/*, preserves user comment, keys & Added Associations.
            self.assertTrue(all(s.ok for s in plugin_off("mpv")))
            text = mimeapps.read_text(encoding="utf-8")
            self.assertIn("# Personal MIME overrides", text)
            self.assertIn("[Added Associations]\nvideo/mp4=vlc.desktop;", text)
            entries = _parse_default_apps(mimeapps)
            self.assertEqual(
                entries,
                {
                    "text/plain": "org.gnome.TextEditor.desktop;",
                    "inode/directory": "thunar.desktop;",
                },
            )

    def test_mime_respects_manual_user_override_and_rejects_symlink(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"
            self.assertTrue(all(s.ok for s in plugin_on("nautilus")))

            # User manually switches inode/directory while nautilus is enabled.
            mimeapps.write_text("[Default Applications]\ninode/directory=yazi.desktop;\n", encoding="utf-8")

            # Replaying post_install keeps the user's manual override intact.
            self.assertTrue(all(s.ok for s in plugin_on("nautilus")))
            self.assertEqual(_parse_default_apps(mimeapps)["inode/directory"], "yazi.desktop;")

            # Disabling nautilus does not clobber the user's manual override.
            self.assertTrue(all(s.ok for s in plugin_off("nautilus")))
            self.assertEqual(_parse_default_apps(mimeapps)["inode/directory"], "yazi.desktop;")

            # Symlink target must be rejected safely.
            real_target = ctx.home / "outside.txt"
            real_target.write_text("keep-me\n", encoding="utf-8")
            mimeapps.unlink()
            mimeapps.symlink_to(real_target)
            steps = plugin_on("nautilus")
            self.assertTrue(any(not s.ok and "hook-failed" in s.detail for s in steps), steps)
            self.assertEqual(real_target.read_text(encoding="utf-8"), "keep-me\n")

    def test_concurrent_mime_hooks_are_serialized(self):
        with TempEnv() as ctx:
            naut_mod = _load_module("nautilus_mime_state", PLUGINS / "nautilus" / "hooks" / "mime_state.py")
            mpv_mod = _load_module("mpv_mime_state", PLUGINS / "mpv" / "hooks" / "mime_state.py")
            with ThreadPoolExecutor(max_workers=2) as pool:
                f1 = pool.submit(naut_mod.activate)
                f2 = pool.submit(mpv_mod.activate)
                f1.result()
                f2.result()

            mimeapps = ctx.env.config_dir / "niri-mimeapps.list"
            entries = _parse_default_apps(mimeapps)
            self.assertEqual(entries["inode/directory"], "org.gnome.Nautilus.desktop;")
            for mime in VIDEO_MIMES:
                self.assertEqual(entries[mime], "mpv.desktop;")

    def test_nautilus_templates_lifecycle_preserves_third_party_and_user_edits(self):
        import xml.etree.ElementTree as ET
        import zipfile

        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            templates_dir = ctx.home / "Templates"
            templates_dir.mkdir(parents=True, exist_ok=True)
            (ctx.env.config_dir / "user-dirs.dirs").write_text(
                'XDG_TEMPLATES_DIR="$HOME/Templates"\n', encoding="utf-8"
            )
            foreign = templates_dir / "Custom.odt"
            foreign.write_bytes(b"foreign-template")
            # Pre-existing Markdown.md must not be overwritten or removed on off.
            existing_md = templates_dir / "Markdown.md"
            existing_md.write_text("# My Header\n", encoding="utf-8")

            steps = plugin_on("nautilus")
            self.assertTrue(all(s.ok for s in steps), steps)

            for name in ("File", "Text.txt", "Table.csv"):
                p = templates_dir / name
                self.assertTrue(p.is_file() and p.read_bytes() == b"", name)

            for name, required_part in (
                ("Office Document.docx", "word/document.xml"),
                ("Office Spreadsheet.xlsx", "xl/worksheets/sheet1.xml"),
                ("Office Presentation.pptx", "ppt/slides/slide1.xml"),
            ):
                p = templates_dir / name
                self.assertTrue(p.is_file() and p.stat().st_size > 0, name)
                with zipfile.ZipFile(p) as zf:
                    self.assertIsNone(zf.testzip(), name)
                    self.assertIn("[Content_Types].xml", zf.namelist(), name)
                    self.assertIn(required_part, zf.namelist(), name)
                    for member in zf.namelist():
                        ET.fromstring(zf.read(member))

            self.assertEqual(existing_md.read_text(encoding="utf-8"), "# My Header\n")
            self.assertEqual(foreign.read_bytes(), b"foreign-template")

            # User edits one Laxland-created template; replay and off must preserve it.
            txt = templates_dir / "Text.txt"
            txt.write_text("custom boilerplate\n", encoding="utf-8")
            replay = plugin_on("nautilus")
            self.assertTrue(all(s.ok for s in replay), replay)
            self.assertEqual(txt.read_text(encoding="utf-8"), "custom boilerplate\n")

            off_steps = plugin_off("nautilus")
            self.assertTrue(all(s.ok for s in off_steps), off_steps)
            for name in (
                "File",
                "Table.csv",
                "Office Document.docx",
                "Office Spreadsheet.xlsx",
                "Office Presentation.pptx",
            ):
                self.assertFalse((templates_dir / name).exists(), name)
            self.assertEqual(txt.read_text(encoding="utf-8"), "custom boilerplate\n")
            self.assertEqual(existing_md.read_text(encoding="utf-8"), "# My Header\n")
            self.assertEqual(foreign.read_bytes(), b"foreign-template")
            self.assertFalse((ctx.env.state_dir / "nautilus" / "templates.json").exists())

    def test_nautilus_templates_custom_dir_migration_and_symlink_rejection(self):
        with TempEnv() as ctx, redirect_stdout(StringIO()), patch(
            "laxland.deploy.engine.missing_packages", return_value=[]
        ):
            custom_dir = ctx.home / "MyTemplates"
            (ctx.env.config_dir / "user-dirs.dirs").write_text(
                'XDG_TEMPLATES_DIR="$HOME/MyTemplates"\n', encoding="utf-8"
            )
            steps = plugin_on("nautilus")
            self.assertTrue(all(s.ok for s in steps), steps)
            expected = (
                "File",
                "Markdown.md",
                "Office Document.docx",
                "Office Presentation.pptx",
                "Office Spreadsheet.xlsx",
                "Table.csv",
                "Text.txt",
            )
            for name in expected:
                self.assertTrue((custom_dir / name).is_file(), name)

            # Moving XDG_TEMPLATES_DIR cleans up unmodified templates from the old directory.
            moved_dir = ctx.home / "TemplatesV2"
            (ctx.env.config_dir / "user-dirs.dirs").write_text(
                'XDG_TEMPLATES_DIR="$HOME/TemplatesV2"\n', encoding="utf-8"
            )
            steps2 = plugin_on("nautilus")
            self.assertTrue(all(s.ok for s in steps2), steps2)
            for name in expected:
                self.assertFalse((custom_dir / name).exists(), name)
                self.assertTrue((moved_dir / name).is_file(), name)

            off_steps = plugin_off("nautilus")
            self.assertTrue(all(s.ok for s in off_steps), off_steps)
            for name in expected:
                self.assertFalse((moved_dir / name).exists(), name)

            # Symlinked Templates directory must be refused safely.
            outside = ctx.home / "outside_dir"
            outside.mkdir()
            moved_dir.rmdir()
            moved_dir.symlink_to(outside)
            bad_steps = plugin_on("nautilus")
            self.assertTrue(any(not s.ok and "hook-failed" in s.detail for s in bad_steps), bad_steps)
            self.assertEqual(list(outside.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
