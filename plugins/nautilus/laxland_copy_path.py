"""Nautilus Python extension: top-level 'Copy Path' menu item.

Deployed to ~/.local/share/nautilus-python/extensions/ by the Laxland nautilus plugin.
Supports Nautilus 4.1, 4.0, and 3.0 MenuProvider signatures and copies local
file/directory absolute paths via wl-copy, xclip, xsel, or a best-effort GTK fallback.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from urllib.parse import unquote, urlparse


_CLIPBOARD_TIMEOUT_SECONDS = 3


def path_from_file_info(file_info) -> str | None:
    """Extract a local file or directory path from a Nautilus FileInfo object."""
    if file_info is None:
        return None
    if file_info.get_uri_scheme() != "file":
        return None
    location = file_info.get_location()
    path = location.get_path() if location is not None else None
    if not path:
        uri = file_info.get_uri() or ""
        parsed = urlparse(uri)
        if parsed.scheme == "file" and parsed.path:
            path = unquote(parsed.path)
    return path if path else None


def paths_from_file_infos(files) -> list[str]:
    """Extract ordered local absolute paths from an iterable of Nautilus FileInfo objects."""
    if not files:
        return []
    paths: list[str] = []
    for file_info in files:
        path = path_from_file_info(file_info)
        if path:
            paths.append(path)
    return paths


def menu_label(
    count: int = 1,
    *,
    is_background: bool = False,
    env: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Return localized (label, tooltip) for the copy-path menu item."""
    source = os.environ if env is None else env
    lang = (
        source.get("LC_ALL")
        or source.get("LC_MESSAGES")
        or source.get("LANG")
        or ""
    ).lower()
    if lang.startswith("zh"):
        if is_background:
            return ("复制当前目录路径", "复制当前目录的绝对路径")
        if count > 1:
            return ("复制路径", f"复制 {count} 项的绝对路径")
        return ("复制路径", "复制绝对路径")
    if is_background:
        return ("Copy Directory Path", "Copy the absolute path of this directory")
    if count > 1:
        return ("Copy Paths", f"Copy absolute paths of {count} items")
    return ("Copy Path", "Copy absolute path")


def resolve_clipboard_commands(
    *,
    env: dict[str, str] | None = None,
    which=shutil.which,
) -> list[list[str]]:
    """Return available clipboard CLI commands ordered for the active session."""
    source = os.environ if env is None else env
    has_wayland = bool((source.get("WAYLAND_DISPLAY") or "").strip())
    has_x11 = bool((source.get("DISPLAY") or "").strip())
    if has_x11 and not has_wayland:
        candidates = (
            ("xclip", ["-selection", "clipboard"]),
            ("xsel", ["--clipboard", "--input"]),
            ("wl-copy", []),
        )
    else:
        candidates = (
            ("wl-copy", []),
            ("xclip", ["-selection", "clipboard"]),
            ("xsel", ["--clipboard", "--input"]),
        )
    commands: list[list[str]] = []
    for binary, extra in candidates:
        resolved = which(binary)
        if resolved:
            commands.append([resolved, *extra])
    return commands


def _copy_via_gtk(text: str) -> bool:
    """Best-effort GTK/GDK clipboard fallback when CLI clipboard tools are unavailable."""
    try:
        import gi

        try:
            gi.require_version("Gdk", "4.0")
            from gi.repository import Gdk

            display = Gdk.Display.get_default()
            if display is None:
                return False
            clipboard = display.get_clipboard()
            if clipboard is None:
                return False
            clipboard.set(text)
            return True
        except (ImportError, ValueError):
            pass

        gi.require_version("Gtk", "3.0")
        gi.require_version("Gdk", "3.0")
        from gi.repository import Gdk, Gtk

        clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        if clipboard is None:
            return False
        clipboard.set_text(text, -1)
        clipboard.store()
        return True
    except Exception:
        return False


def copy_text_to_clipboard(
    text: str,
    *,
    env: dict[str, str] | None = None,
    which=shutil.which,
    popen=subprocess.Popen,
    gtk_fallback=None,
) -> bool:
    """Copy UTF-8 text to the clipboard using CLI tools, falling back to GTK if needed."""
    if not text:
        return False
    payload = text.encode("utf-8")
    for argv in resolve_clipboard_commands(env=env, which=which):
        try:
            proc = popen(
                argv,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            proc.communicate(payload, timeout=_CLIPBOARD_TIMEOUT_SECONDS)
            if proc.returncode == 0:
                return True
        except subprocess.TimeoutExpired:
            try:
                proc.kill()
                proc.communicate()
            except OSError:
                pass
        except OSError:
            continue
    fallback = _copy_via_gtk if gtk_fallback is None else gtk_fallback
    return bool(fallback(text))


def copy_paths(
    paths: list[str],
    *,
    env: dict[str, str] | None = None,
    which=shutil.which,
    popen=subprocess.Popen,
    gtk_fallback=None,
) -> bool:
    """Copy one or more paths (newline-separated, no trailing newline) to the clipboard."""
    clean = [p for p in paths if p]
    if not clean:
        return False
    return copy_text_to_clipboard(
        "\n".join(clean),
        env=env,
        which=which,
        popen=popen,
        gtk_fallback=gtk_fallback,
    )


try:
    import gi

    for _version in ("4.1", "4.0", "3.0"):
        try:
            gi.require_version("Nautilus", _version)
            break
        except ValueError:
            continue

    from gi.repository import GObject, Nautilus
except (ImportError, ValueError):
    # Allows pure-Python helper imports in minimal/headless test environments.
    GObject = None
    Nautilus = None


if GObject is not None and Nautilus is not None:

    class LaxlandCopyPathExtension(GObject.GObject, Nautilus.MenuProvider):
        """Expose a top-level 'Copy Path' menu item for items and folder backgrounds."""

        def _make_item(self, name: str, paths: list[str], *, is_background: bool = False):
            label, tip = menu_label(len(paths), is_background=is_background)
            item = Nautilus.MenuItem(
                name=name,
                label=label,
                tip=tip,
                icon="edit-copy",
            )
            item.connect("activate", self._on_activate, list(paths))
            return item

        def _on_activate(self, _menu_item, paths: list[str]) -> None:
            copy_paths(paths)

        def get_file_items(self, *args):
            """Handle both Nautilus 4 ``(files,)`` and Nautilus 3 ``(window, files)``."""
            if not args:
                return []
            files = args[0] if len(args) == 1 else args[1]
            paths = paths_from_file_infos(files)
            if not paths:
                return []
            return [self._make_item("LaxlandCopyPath::copy_paths", paths, is_background=False)]

        def get_background_items(self, *args):
            """Handle both Nautilus 4 ``(folder,)`` and Nautilus 3 ``(window, folder)``."""
            if not args:
                return []
            folder = args[0] if len(args) == 1 else args[1]
            path = path_from_file_info(folder)
            if not path:
                return []
            return [self._make_item("LaxlandCopyPath::copy_background", [path], is_background=True)]
