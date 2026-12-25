"""Laxland TUI: record + activity area, one short inline Textual run per decision.

Textual lives only under laxland/tui/; the engine stays standard library.
Contract: docs/tech/tui-design-system.md.
"""


def ensure_textual() -> None:
    """Make `import textual` work, raising ImportError when it is missing.

    The launcher runs `python3 -I -S`: -S skips site initialization, so
    system-packaged Textual is invisible on sys.path even when installed.
    Bootstrap purelib/platlib paths from the default and distro system schemes
    first (stdlib sysconfig works without the site module, covering Arch's
    `posix_prefix`, Fedora's `rpm_prefix`, and Debian/Ubuntu's `deb_system`);
    the second import raises the real ImportError for callers that want to
    render guidance from it.
    """
    try:
        import textual  # noqa: F401
        return
    except ImportError:
        pass
    import os
    import sys
    import sysconfig

    available = set(sysconfig.get_scheme_names())
    schemes = []
    for scheme in (sysconfig.get_default_scheme(), "rpm_prefix", "deb_system", "posix_prefix"):
        if scheme in available and scheme not in schemes:
            schemes.append(scheme)
    for scheme in schemes:
        paths = sysconfig.get_paths(scheme)
        for key in ("purelib", "platlib"):
            directory = paths.get(key)
            if directory and directory not in sys.path and os.path.isdir(directory):
                sys.path.append(directory)
    import textual  # noqa: F401


def runtime_problem() -> str:
    """Probe the APIs the activity area needs, not a distributor's version string."""
    from inspect import signature

    try:
        ensure_textual()
        from textual.content import Content  # noqa: F401
        from textual.theme import BUILTIN_THEMES
        from textual.widgets import OptionList
    except ImportError as exc:
        return str(exc)
    if "compact" not in signature(OptionList).parameters:
        return "OptionList does not support compact mode"
    if not (BUILTIN_THEMES.get("ansi-dark") or BUILTIN_THEMES.get("textual-ansi")):
        return "no built-in ANSI theme"
    return ""


def main() -> int:
    from laxland.tui.flow import run
    return run()
