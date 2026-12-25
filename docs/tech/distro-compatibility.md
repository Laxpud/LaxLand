# 多发行版兼容

> 本页是 Arch、Ubuntu 与 Fedora 兼容性、依赖供给与实测边界的统一参考，运行时行为与包映射以 `laxland/system/platform.py`、`laxland/system/pkg.py` 与 `plugins/*/manifest.toml` 为准；阶段进度只在 [ROADMAP](../../ROADMAP.md) 维护。

## 跨发行版适配总表

以下为全部 **19 个插件**与核心工具链的当前供给方式（Arch / 衍生版沿用顶层 `packages` / `packages_aur` 声明与 `packaging/` 本地打包流程）：

| 项目 | Ubuntu（26.04 基线） | Fedora（44+ 传统稳定版） | 关键备注 |
| --- | --- | --- | --- |
| **核心依赖** (`core_requirements`) | 官方 APT 15 项 + 手动 `JetBrainsMono Nerd Font` | 官方 RPM 14 项 + 手动 `starship`、`JetBrainsMono Nerd Font` | Fedora `ffmpeg-free` 可由已装 RPM Fusion `ffmpeg` 满足；`mpvpaper` 属可选视频壁纸能力，不进核心 |
| `niri` | 需预配 APT 源（`niri`） | 官方 RPM（`niri`） | 蓝图要求 Niri `>= 26.04`；Fedora 44 须启用 `updates` 源 |
| `umbriel` | 不支持（`supported = false`） | 不支持（`supported = false`） | Arch 原生支持（实验性）；Ubuntu 暂缺官方稳定包，Fedora Terra 45 已有 `1.1.0` 待适配验收 |
| `mango` | 不支持（`supported = false`） | 不支持（`supported = false`） | Fedora 官方无包；此前按 Terra `0.19.8` 缺 `dwindle_smart_resize` 禁用，Terra 45 已升至 `0.19.21` 待复核 |
| `noctalia` | 需预配源（`noctalia`）+ 官方 APT 5 项 | 官方 RPM 5 项（或 Terra `noctalia`） | Fedora 44 须启用 `updates` 源获取 Noctalia V5；Ubuntu 额外拆分 `python3-gi-cairo` |
| `theme` | 手动探测（`adw-gtk3`） | 官方 RPM（`adw-gtk3-theme`） | Ubuntu 探测系统或用户主题目录下的 `adw-gtk3` / `adw-gtk3-dark` |
| `gtk-theme` | 无系统包（`packages = []`） | 无系统包（`packages = []`） | GTK3/GTK4 Material You 配色模板，经 Noctalia drop-in 钩子自治 |
| `qt-theme` | 无系统包（`packages = []`） | 无系统包（`packages = []`） | Qt/KDE 动态配色与 Breeze 会话隔离，经 Noctalia drop-in 与钩子自治 |
| `icons` | 无系统包（`packages = []`） | 无系统包（`packages = []`） | 本地图标与光标覆写层（`Laxland-Icons`）与钩子自治 |
| `xdg-desktop-portal` | 官方 APT 3 项 | 官方 RPM 5 项（含 `-wlr`、`gnome-keyring`） | `merge` 仅部署合成器专属路由，不覆写用户自改 `portals.conf` |
| `nautilus` | 官方 APT（`nautilus`、`python3-nautilus`、`ffmpegthumbnailer`） | 官方 RPM（`nautilus`、`nautilus-python`）+ RPM Fusion Free（`ffmpegthumbnailer`） | 顶层右键「在 `<终端>` 中打开」与「复制路径」扩展及目录默认 MIME；Fedora `ffmpegthumbnailer` 触发 RPM Fusion 交互预检 |
| `mpv` | 官方 APT（`mpv`、`mpv-mpris`） | RPM Fusion Free（`mpv`、`mpv-mpris`） | 内置 `uosc`/`memo`/`thumbfast`/`autoload`、Noctalia 动态配色与视频默认 MIME；Fedora 触发 RPM Fusion 交互预检 |
| `fcitx5-rime` | 官方 APT 7 项 + 手动 `rime-ice` | 官方 RPM 9 项 + 手动 `rime-ice` | `merge` 目标 `~/.config/fcitx5`；`rime-ice` 探测 `rime_ice.schema.yaml` |
| `greeter` | 需预配源（`noctalia-greeter`）+ 官方 APT（`greetd`） | 不支持（`supported = false`） | Ubuntu 由系统包持有 TOML 与 `_greetd`；Fedora 尚未验收 hook 与 SELinux 集成 |
| `fish` | 官方 APT（`fish`、`curl`、`tar`） | 官方 RPM（`fish`、`curl`、`tar`） | 显式声明 `curl`、`tar` 供 Fisher 钩子运行；内置 `proxy` 与 `laxhelp` |
| `starship` | 官方 APT（`starship`） | 手动探测（`starship`） | Fedora 官方无包，可由 Terra 或手动二进制提供 |
| `kitty` | 官方 APT（`kitty`） | 官方 RPM（`kitty`） | 优先 `Maple Mono NF CN`，缺失时自动生成回退片段切至 `JetBrains Mono` 并由 `doctor` 核验 |
| `fastfetch` | 官方 APT（`fastfetch`） | 官方 RPM（`fastfetch`） | — |
| `zed` | 手动探测（`zed`） | 手动探测（`zed`） | 探测 `zed` 可执行文件；Fedora 可由 Terra（`zed-cli`）或官方安装提供 |
| `wallpapers` | 无系统包（`packages = []`） | 无系统包（`packages = []`） | 外部壁纸包仅在执行 `hooks/install-pack` 时需 `git`；视频壁纸可选 `mpvpaper` |

## 跨发行版共同边界

- **平台识别与严格映射**：`current_platform()` 读取 `/etc/os-release`（仅当 `ID` 缺失时才以 PATH 中的 `pacman` 回退判定 Arch，不因其他发行版偶然存在 `pacman` 误判）。除无包依赖的纯状态 `runtime` 插件外，非 Arch 插件一律经封闭子表 `[platforms.<distro>]` 声明（契约见 [manifest-schema](../reference/manifest-schema.md#平台依赖覆盖)），不回退 Arch/AUR 包名；`packaging/gen-deps.py` 只读顶层 Arch 字段。
- **严禁静默改源与安装前预检**：引擎绝不静默添加 PPA / COPR / Terra / RPM Fusion、导入密钥或修改系统源配置。`on <plugin>` 在装包与部署前校验依赖闭包；`install full` 先安装核心依赖再逐插件启用——任一环节存在缺失 `manual:` 或 `unsupported:` 时 `supply_blocked()` 直接中止，不静默跳过；`off` 只停用配置，绝不卸载系统包。
- **手动资源探针**：`manual_resource_installed()` 对字体走 `fc-list` 精确字族名匹配（不做回退替代），对 `rime-ice` 查 `/usr/share/rime-data` 或 `$XDG_DATA_HOME/fcitx5/rime` 下的 `rime_ice.schema.yaml`，对 `adw-gtk3` 查主题目录，对命令查可执行文件。
- **XDG 布局边界**：仅支持默认 XDG 根目录布局，自定义 `XDG_*` 路径在写入前由 `validate_xdg_layout()` 拒绝（见 [文件保留契约](file-preservation.md#xdg-根目录边界)）。

## Ubuntu（26.04）

适配基线为 Ubuntu 26.04（`ubuntu`、官方风味及 `ID_LIKE` 含 `ubuntu` 均路由至 `ubuntu` 后端，但不保证衍生版源与桌面版本已验收）。

- **APT / dpkg 校验边界**：安装前先以 `dpkg-query` 核对 `ii` 安装状态，若请求包均已安装则不要求 APT 源索引；存在未安装包时再以 `apt-cache policy` 核对源索引与候选版本，索引不可用时报错中止。`laxland pkg upgrade` 执行 `sudo apt-get upgrade`，`remove` 执行 `sudo apt-get remove`（不含 `autoremove`、`purge` 或发行版升级）。
- **需预配第三方 APT 源**：`niri`、`noctalia` 与 `noctalia-greeter` 需用户预先配置兼容 APT 源；Ubuntu 26.04 的 Noctalia 源须包含 `resolute-backports/` 以满足 wlroots 运行库依赖。
- **包拆分与插件细节**：
  - `theme` 声明 `packages = []`、`manual = ["adw-gtk3"]`，探测 `/usr/share/themes`、`~/.local/share/themes` 或 `~/.themes` 下的 `adw-gtk3` / `adw-gtk3-dark`。
  - `noctalia` 附带的 Orbit 使用 GTK3 `draw` 信号绘制 Cairo 内容，Ubuntu 将 GI 转换器拆为 `python3-gi-cairo`，因此清单同时声明 `python3-cairo`、`python3-gi-cairo`、`python3-gi`、`gir1.2-gtklayershell-0.1` 与 `wl-clipboard`；GTK CSS 钩子经 `~/.local/state/laxland/noctalia-gtk.owned` 校验归属，不覆盖用户自写样式。
  - `fcitx5-rime` 以 `morphology = "merge"` 部署到 `~/.config/fcitx5`（APT 7 项 + `manual = ["rime-ice"]`），钩子经 `~/.local/state/laxland/fcitx5-rime.owned` 仅清理未改动受管文件。
  - `umbriel` 与 `mango` 声明 `supported = false`。
- **Greeter 边界**：Ubuntu 包由系统持有 `/etc/greetd/noctalia-greeter.toml` 与 `_greetd` 用户。启用前 `laxland/system/greeter.py:ubuntu_greeter_error()` 校验 TOML（命令指向 `/usr/bin/noctalia-greeter-session`、用户为非特权 `_greetd`）、二进制属主/权限及 `systemctl show greetd --property=ExecStart`；`/etc/polkit-1/rules.d` 权限为 `0750`，`read_root_file()` 以提权只读方式探测。`activate` 先备份已有 polkit 规则并写入仅允许本地活动会话中 `sudo` 组成员免密执行 `org.noctalia.greeter.sync-appearance` 的规则，同时仅切换下次启动的显示管理器并记录原值于 `/etc/greetd/laxland-display-manager`；`off` 严格按记录回滚显示管理器与原 polkit 规则（如存在），并保留软件包与 `/var/lib/noctalia-greeter` 数据。
- **会话与 TUI 限制**：Niri 26.04 未实现 GNOME portal 的 `InteractiveScreenshot`，portal 全屏截图仅支持单输出（双屏请用 `shell-action.sh` 或 Niri 自身快捷键）；渲染默认 `screenshot-path` 后引擎会预建本地化图片目录下的 `Screenshots`。本机缺少或过旧的 Textual 由 `laxland/tui/__init__.py:runtime_problem()` 拦截并回退行式 CLI。

## Fedora（44+ 传统稳定版）

- **支持范围与拒绝条件**：仅支持官方维护期内的传统可变 `dnf`/`dnf5` 稳定版（**F44+**，`ID=fedora`；`ID_LIKE=fedora` 衍生版不回退）。出现以下任一条件即判 `unsupported`，阻断包供给与整装流程（纯配置部署不触发包安装）：
  - `VERSION_ID < 44`（F43 及以下 EOL）或缺失/非数字版本号；
  - `RELEASE_TYPE != stable`（拒绝 Rawhide 等预发布版）；
  - 不可变或映像式变体：存在 `/run/ostree-booted`、`VARIANT_ID` 属显式拒绝集合（`silverblue` / `kinoite` / `sericea` / `onyx` / `sway-atomic` / `budgie-atomic` / `cosmic-atomic` / `iot` / `coreos`），或 `bootc status --json` 报告 `status.booted` 非空。
- **DNF / RPM 策略**：`dnf_command()` 优先 `dnf` 回退 `dnf5`；安装前经 `rpm -q` 与 `dnf --cacheonly repoquery --available` 预检（同时检查输出诊断，避免跳过失效源却静默返回 0）；`remove` 附带 `--setopt=clean_requirements_on_remove=False` 防止误清依赖；核心 `ffmpeg-free` 在本机已装 RPM Fusion `ffmpeg` 或 PATH 已有 `ffmpeg` 时自动视作满足。
- **RPM Fusion + Terra 交互式预检（严禁静默改源）**：
  - **源分层**（`laxland/system/platform.py` 中的 `FEDORA_PACKAGE_REPOS`）：Fedora 官方源优先；多媒体编解码、`mpv`、`mpv-mpris`、`ffmpegthumbnailer` 等走 **RPM Fusion Free**；Fedora 官方源与 RPM Fusion 均缺失的桌面包（如 `matugen`、`starship`、`noctalia` 等）走 **Terra (Fyra Labs)**。
  - **交互门禁**：`laxland doctor` 以只读方式经 `dnf repolist --enabled` 探测所需第三方源；装包预检在发现缺失源时，向用户明确列出「缺失的源名、服务于哪些插件与包、以及将执行的确切 `sudo dnf install` 命令」，**仅在用户交互确认开启后**才执行启用；非交互或用户拒绝时绝不修改系统源配置，并按可见失败规则中止受影响项。
- **官方源与 `updates` 门槛**：F44 须启用 `updates` 源才能获取 `niri >= 26.04`（F44 release 为 `25.11`）与 `noctalia` V5（`DependencyProbe` 与 `doctor` 通过 `niri --version` 与 `niri validate` 复核）；`cliphist`、`adw-gtk3-theme` 与 `xdg-desktop-portal-wlr` 均在 F44+ 官方源中。
- **关键实测坑点**：
  1. **`matugen` 版本兼容**：F44/45 官方 RPM 为 `3.1.0`，不支持 `--source-color-index` 与 `.default.color` 输出结构；`DependencyProbe.missing()` 探测 `matugen --source-color-index 0 image --help` 并在失败时提示不兼容；第三方 Terra 的 `matugen 4.2.0` 已验证兼容。
  2. **`python3-textual` 路径与跨发行版引导**：F44（`4.0.0`）与 F45（`8.1.1`）官方包均满足 LaxLand Textual TUI 契约；因 Fedora 在 `python3 -I -S` 下默认 scheme 指向 `/usr/local`，`laxland/tui/__init__.py` 中的 `ensure_textual()` 同时加载默认 scheme 与 `rpm_prefix` / `deb_system` / `posix_prefix` 的 `purelib` / `platlib`，缺包安装与回退提示由 `laxland/system/platform.py` 中的 `textual_package()` 按发行版映射（Fedora / Ubuntu 使用 `python3-textual` 与 `dnf` / `apt`）。
  3. **`umbriel` / `mango` / `greeter`（当前 `supported = false`）**：Terra 45 现已提供 `umbriel 1.1.0` 与 `xdg-desktop-portal-umbriel 1.1.0`（待补 `plugins/umbriel/manifest.toml` 与 `laxland/system/platform.py` 的 Terra 映射并验收配置兼容）；Terra 45 的 `mangowm` 已升至 `0.19.21`（旧禁用依据为 `0.19.8` 不支持 `dwindle_smart_resize`，待复核新版）；Terra 45 已有 `noctalia-greeter 1.7.3`，但因尚未完成 Fedora 专属 `greetd` / SELinux `restorecon` / `0750` polkit 钩子验收仍保持禁用。
  4. **`pam_fprintd` 指纹认证导致 TUI 密码框必败（待修）**：Fedora 笔记本在 `/etc/pam.d/system-auth` 启用 `pam_fprintd.so` 时，`laxland/tui/backend.py` 的 `_verify_sudo_password()` 执行 `sudo -S -p "" -v`（`capture_output=True`、`timeout=15`）会先阻塞等待指纹扫描约 30 秒且吞掉提示，15 秒超时后误报密码验证失败；临时绕过为启动前先在终端执行 `sudo -v`，待改由 `ensure_sudo()` 在指纹 PAM 场景下挂起 TUI 走原生交互 `sudo -v`。
  5. **跨发行版插件文案残留 Arch 措辞（待修）**：`plugins/fcitx5-rime/manifest.toml` 的 `description` 写死「含 AUR 包 / uses AUR」，在 Fedora / Ubuntu 面板中展示不准确，待改为平台中立描述。
  6. **TUI 失败态提示与 404 默认社区源（待修）**：在 TUI 中启用被 `supported = false` 阻断的插件（如 `greeter`、`mango`）时，步骤失败但顶部标题仍误显绿勾 `✓`，且 `plugins/*/manifest.toml` 的 `reason` 与 `unsupported:` 前缀未做中文双语化；另外 `laxland/deploy/repos.py` 仍内置不存在的默认仓 `https://github.com/Laxpud/laxland-plugins`（HTTP 404），导致仓库页始终显示「未同步 / 0 个插件」。
  7. **缺失 `Inter` 字体影响 Noctalia 组件排版（待定）**：Fedora 45 实机中，除 `JetBrainsMono Nerd Font` 外，`Inter` 也不在默认或核心 RPM 列表中；缺失时 `fc-match` 会回退到 Noto CJK，影响 Noctalia `orbit` 与 `wallpaper_picker` 渲染。Fedora 官方源提供 `rsms-inter-fonts`，待评估纳入 Fedora 核心依赖或保留文档提示。
  8. **`starship` 经 `mise` 安装时的同会话 `doctor` 假阴性**：当用户选择通过 `mise` 与 `~/.config/environment.d/` 提供 `starship` 且尚未注销重登桌面会话时，当前会话的 `PATH` 还未包含 `~/.local/share/mise/shims`，`laxland doctor` 会报 `PATH 中缺少 starship`，重登桌面会话后自动消失。
  9. **旧桌面环境（如 DMS）迁移残留冲突**：在曾安装过 DMS（DankMaterialShell）的 Fedora 机器上，`~/.config/systemd/user/niri.service.wants/dms.service` 仍会随 Niri 自启并与 Noctalia 争抢桌面外壳；`laxland doctor` 暂未探测此类历史 Niri 会话竞争服务，迁移前需手动停用或清理。
  10. **手动与推荐来源**：`starship`、`zed`、`mpvpaper`（可选视频壁纸）与 `JetBrainsMono Nerd Font` 均不在官方源，可按需通过 Terra 或手动方式提供；`rime-ice` 为纯手动数据资源。
- **验证边界**：F44/45 包名、版本、交互预检与二进制特性已对照官方/Terra 元数据、解包 RPM 与单测核实，**实机 Fedora 图形登录会话验收待补**（见 [ROADMAP](../../ROADMAP.md)）。
