<a id="readme-top"></a>

<div align="right">
  <strong>English</strong> | <a href="README.zh-CN.md">简体中文</a>
</div>

<div align="center">

<h1>LaxLand</h1>

<p><strong>A modular, reversible Linux Wayland desktop plugin engine for Arch, Ubuntu, and Fedora.</strong><br />
<sub>19 atomic plugins · 3 Wayland compositors · Noctalia V5 Monet theming · Zero symlinks</sub></p>

<p>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Arch_Linux?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:archlinux&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@1793D1)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Arch_Linux?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:archlinux&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@1793D1)" alt="Arch Linux" /></picture></a>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Ubuntu_26.04?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:ubuntu&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@E95420)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Ubuntu_26.04?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:ubuntu&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@E95420)" alt="Ubuntu 26.04" /></picture></a>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Fedora_44+?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:fedora&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@51A2DA)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Fedora_44+?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:fedora&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@51A2DA)" alt="Fedora 44+" /></picture></a>
  <a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/GPL--3.0?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=material-symbols:balance&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@CFADFF)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/GPL--3.0?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=material-symbols:balance&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@7548A3)" alt="License: GPL-3.0" /></picture></a>
</p>

<p><sub><a href="llms-wiki/distro-compatibility.md">Distro Matrix</a> · <a href="llms-wiki/operation-map.md">CLI Reference</a> · <a href="CHANGELOG.md">Changelog</a> · <a href="ROADMAP.md">Roadmap</a></sub></p>

</div>

## What It Does

**LaxLand** (`laxland`) manages a complete Linux Wayland desktop as **19 independently switchable plugins**. Every plugin deploys via atomic file copies into `~/.config/` (never symlinks), records managed hashes in `~/.local/state/laxland/state.json`, and withdraws cleanly when disabled.

- **Reversible plugins & Vault withdrawal**: Run `laxland on <plugin>` to enable and `laxland off <plugin>` to remove managed files cleanly. Personal edits in `__custom__` files or manifest-preserved paths (`monitor.kdl`, etc.) are moved to `~/.local/state/laxland/vault/<plugin>/` on disable and restored on re-enable. System packages are never silently uninstalled.
- **Zero-dependency core**: The engine runs on pure Python 3.11+ standard library (zero `pip` packages required; optional `python-textual` unlocks the interactive TUI panel).
- **Unified 3-WM experience**: Ships hardware-neutral `input` templates and a shared keybind matrix across **Niri**, **Umbriel**, and **Mango**, paired with **Noctalia V5** and a unified screenshot gateway (`~/.config/laxland/scripts/shell-action.sh`):
  - `Mod + Direction` focus · `Mod+Shift + Direction` move window · `Mod+Ctrl + Direction` in-monitor adjust/swap · `Mod+Shift+Ctrl + Direction` throw across monitors
  - `Mod+1..9` / `Mod+Shift+1..9` workspace switch & move · `Mod+Q` close · `Mod+C` center · `Mod+F` maximize · `Mod+Shift+F` fullscreen · `Mod+A` Orbit launcher · `Mod+~` scratchpad
  - `Print` / `Mod+Shift+S` region screenshot · `Ctrl+Print` / `Mod+Ctrl+S` fullscreen copy · `Alt+Print` active window screenshot (Noctalia freeze-annotate when running, native WM fallback otherwise)
- **Global Monet theming**: Pulls Material You palettes from static or video wallpapers through `noctalia`, shared `theme` templates, and neutral `gtk-theme`, `qt-theme`, and `icons` overlay plugins.

### Included Plugins (19)

| Category | Plugins | Highlights |
| --- | --- | --- |
| **Compositors** | `niri`, `umbriel`, `mango` | Hardware-neutral `input` templates, unified keybinds, switchable slot forms (`effects`, `glow`, `layout`) |
| **Shell & Theming** | `noctalia`, `theme`, `gtk-theme`, `qt-theme`, `icons`, `wallpapers` | Noctalia V5 bar/notifications/Orbit tools, shared GTK3/GTK4 `@media` & Qt/KDE Monet templates, icon & cursor overlay |
| **Desktop & Apps** | `nautilus`, `mpv`, `fcitx5-rime`, `greeter`, `xdg-desktop-portal` | `nautilus` top-level "Open in `<Terminal>`" Python extension & video thumbnails; `mpv` with `uosc`/`memo`/`thumbfast` & dynamic theme; Fcitx5 + NyxMellow skin + `rime-ice`; greetd Noctalia Greeter; Wayland portals |
| **Terminal & Dev** | `fish`, `kitty`, `starship`, `fastfetch`, `zed` | `fish` unified `proxy {on\|off\|status}`, `laxhelp`, `fzf`/`eza`/`yazi` helpers & Fisher plugins; `kitty` `Ctrl+Scroll` font scaling, transparency forms & `Maple Mono NF CN` → `JetBrains Mono` automatic fallback |

### Multi-Distro Support Matrix

| Distribution | Package Backend | Supported Scope & Notes |
| --- | --- | --- |
| **Arch Linux** (and Arch derivatives) | `pacman` + AUR helper (`paru` / `yay` / `shelly`) | All 19 plugins supported. Local Arch package definition in [packaging/README.md](packaging/README.md). |
| **Ubuntu** (26.04 baseline) | `apt-get` / `dpkg` | Core plugins, `niri`, `noctalia`, `greeter`, `nautilus`, `mpv`, `fcitx5-rime`, `fish`, `kitty`, `starship`, `fastfetch`, `zed`, themes/icons. External APT repos (`niri`, `noctalia`, `noctalia-greeter`) and manual fonts/`adw-gtk3`/`rime-ice`/`zed` must be prepared by the user. `umbriel` and `mango` are marked unsupported. |
| **Fedora** (mutable `dnf`/`dnf5` >= 44 stable) | `dnf` / `dnf5` + `rpm` | Traditional mutable stable releases only (**EOL <= 43, Rawhide, and immutable OSTree/Atomic/bootc variants are refused**; Fedora 44 requires `updates` enabled for `niri >= 26.04` and Noctalia V5). Uses an **interactive opt-in preflight for RPM Fusion & Terra** — LaxLand detects missing third-party repos (RPM Fusion Free for multimedia/`mpv`/`ffmpegthumbnailer`, Terra for packages absent from Fedora official & RPM Fusion), shows the exact `sudo dnf install` command and affected plugins, and **never silently mutates system repositories** without explicit confirmation. `umbriel`, `mango`, and `greeter` are marked unsupported. |

See [llms-wiki/distro-compatibility.md](llms-wiki/distro-compatibility.md) for the complete per-plugin table and platform notes.

## Prerequisites

- **Linux** with **Python 3.11+**, `git`, and a non-root user account (`laxland` refuses to run as `root`).
- **Default XDG root directories** (`~/.config`, `~/.cache`, `~/.local/share`, `~/.local/state`). Custom `XDG_*` base overrides are rejected before writing.
- **Per-distro repo setup**:
  - **Arch**: official repos + an AUR helper (`paru`, `yay`, or `shelly`) for AUR plugins.
  - **Ubuntu**: pre-configured compatible APT sources for `niri` / `noctalia` / `noctalia-greeter` if enabling those plugins.
  - **Fedora >= 44**: mutable `dnf`/`dnf5` install with `updates` enabled; optional RPM Fusion / Terra repositories are offered interactively during preflight.

## Quick Start

Clone the repository and run the one-time bootstrap script:

```bash
git clone --depth 1 https://github.com/Laxpud/LaxLand.git ~/LaxLand
cd ~/LaxLand && ./install.sh
```

Or run the standalone online bootstrap:

```bash
curl -fsSL --connect-timeout 10 https://raw.githubusercontent.com/Laxpud/LaxLand/main/install.sh | bash
```

Once installed, `laxland` is linked into `~/.local/bin/laxland` (on Arch, you can also build a local system package from `packaging/PKGBUILD` via `makepkg -si`).

### Common Commands & Safe Rollback

```bash
laxland                        # Open the interactive TUI control panel
laxland list                   # Show all 19 plugins, enabled states, and active forms
laxland on <plugin>            # Disclose packages, deploy atomically, and enable a plugin
laxland off <plugin>           # Archive __custom__/preserve to Vault and remove managed files
laxland use <plugin> <form>    # Switch a plugin form (e.g. kitty transparent, niri slot glow)
laxland doctor                 # Check Synced/Drifted/Ghost status, fonts, and system health
laxland snapshot "before edit" # Save a timestamped config snapshot (30-snapshot rolling retention)
laxland rollback               # Restore a previous config snapshot (--keep-custom preserves edits)
laxhelp                        # In Fish: quick keybind and CLI cheatsheet
```

> [!NOTE]
> Place personal overrides in files or directories whose name contains `__custom__` (for example `__custom__.kdl` or `__custom__.conf`), or in manifest-preserved files such as `monitor.kdl`. Updates and form switches leave them untouched.

## Documentation

| Document | Contents |
| --- | --- |
| [Distro Compatibility](llms-wiki/distro-compatibility.md) | Full Arch / Ubuntu / Fedora matrix, Fedora RPM Fusion & Terra preflight, and caveats |
| [CLI Reference](llms-wiki/operation-map.md) | Complete list of `laxland` verbs and subcommands |
| [Forms](llms-wiki/forms.md) | Whole-plugin forms, slot axes (`effects`, `glow`, `layout`), and user forms |
| [File Preservation](llms-wiki/file-preservation.md) | `__custom__` Dunder protocol, `preserve`, and XDG boundary |
| [Architecture Overview](llms-wiki/overview.md) | Repository layout, engine design, and full technical wiki index |
| [Changelog](CHANGELOG.md) | Release and fork modification history |
| [Roadmap](ROADMAP.md) | Active milestones and verification checklist |

## Contributing

Issues and pull requests are welcome at [Laxpud/LaxLand](https://github.com/Laxpud/LaxLand). Daily development happens on `dev` (or short-lived `feat/*` / `fix/*` branches); `main` tracks the stable release state. Before opening a PR, read [AGENTS.md](AGENTS.md) for architecture invariants and targeted test commands.

## License & Upstream Credits

LaxLand is free software licensed under the **GNU General Public License v3.0 (`GPL-3.0-only`)** — see [LICENSE](LICENSE) for the full text. The bundled fallback wallpaper `plugins/wallpapers/lawson_fuji.webp` is sourced from Wallhaven and is outside the code license; third-party icon assets and licenses are documented in [plugins/icons/SOURCES.md](plugins/icons/SOURCES.md).

**Upstream Attribution & Modification Notice (GPL-3.0 §5(a)):**
- LaxLand is an independent GPL-3.0 derivative and multi-distro hard fork of **[ech678/Nyxuri](https://github.com/ech678/Nyxuri)** created by **Echoes678** and its [contributors](https://github.com/ech678/Nyxuri/graphs/contributors).
- Independently modified by **Laxpud** since **2026-12** to remove the custom Quickshell desktop (`Nyxuri Shell`), rename the stack to `LaxLand` / `laxland`, expand Arch/Ubuntu/Fedora support (including interactive Fedora RPM Fusion & Terra preflight), unify Niri/Umbriel/Mango keybinds and hardware-neutral input templates, neutralize theme/icon overlays, and add standalone `nautilus` and `mpv` plugins. See [CHANGELOG.md](CHANGELOG.md) for the complete history.

**Ecosystem Inspirations & References:**
- [Noctalia](https://github.com/noctalia-dev/noctalia) · [RanXOM/glassy-niri](https://github.com/RanXOM/glassy-niri) · [SHORiN-KiWATA/shorin-niri](https://github.com/SHORiN-KiWATA/shorin-niri) · [sanweiya/fcitx5-mellow-themes](https://github.com/sanweiya/fcitx5-mellow-themes) · [StarWhiteIsBusy/Round-Simple-Fcitx5-Skin](https://github.com/StarWhiteIsBusy/Round-Simple-Fcitx5-Skin)

---

<div align="right">
  <a href="#readme-top">↑ Back to top</a>
</div>
