<a id="readme-top"></a>

<div align="right">
  <a href="README.md">English</a> | <strong>简体中文</strong>
</div>

<div align="center">

<h1>LaxLand</h1>

<p><strong>面向 Arch、Ubuntu 与 Fedora 的模块化、可逆 Linux Wayland 桌面插件引擎。</strong><br />
<sub>19 个原子插件 · 3 套 Wayland 合成器 · Noctalia V5 全局 Monet 取色 · 零软链接</sub></p>

<p>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Arch_Linux?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:archlinux&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@1793D1)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Arch_Linux?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:archlinux&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@1793D1)" alt="Arch Linux" /></picture></a>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Ubuntu_26.04?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:ubuntu&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@E95420)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Ubuntu_26.04?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:ubuntu&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@E95420)" alt="Ubuntu 26.04" /></picture></a>
  <a href="llms-wiki/distro-compatibility.md"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/Fedora_44+?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:fedora&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@51A2DA)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/Fedora_44+?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=simple-icons:fedora&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@51A2DA)" alt="Fedora 44+" /></picture></a>
  <a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="https://badgewind.agmmnn.workers.dev/GPL--3.0?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@58446D)%2Cbg-(@2B223A)%2Ctext-(@E5D8FA)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=material-symbols:balance&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@CFADFF)" /><img height="32" src="https://badgewind.agmmnn.workers.dev/GPL--3.0?font=inter&amp;textShadow=false&amp;badgeStyle=h-(32px)%2Crounded-full%2Cborder%2Cborder-solid%2Cborder-(@D7C7ED)%2Cbg-(@F3EDFC)%2Ctext-(@59416F)&amp;leftStyle=h-full%2Cbg-transparent%2Crounded-full%2Cpx-3%2Cpy-0%2Ctext-(12px)%2Cleading-(16px)%2Cfont-medium&amp;icon=material-symbols:balance&amp;iconStyle=w-(15px)%2Ch-(15px)%2Cmr-(5px)%2C-translate-y-(0.75px)%2Ctext-(@7548A3)" alt="许可证：GPL-3.0" /></picture></a>
</p>

<p><sub><a href="llms-wiki/distro-compatibility.md">发行版支持矩阵</a> · <a href="llms-wiki/operation-map.md">CLI 命令手册</a> · <a href="CHANGELOG.md">变更记录</a> · <a href="ROADMAP.md">路线图</a></sub></p>

</div>

## 适合做什么

**LaxLand**（命令行与包名 `laxland`）把整套 Linux Wayland 桌面配置拆成 **19 个可独立开关的插件**。所有配置都以原子复制写入 `~/.config/`（绝不创建软链接），在 `~/.local/state/laxland/state.json` 记录受管文件哈希，关闭插件时干净撤回。

- **可逆开关与 Vault 干净撤回**：`laxland on <插件>` 开启插件，`laxland off <插件>` 抹净受管配置。名称含 `__custom__` 的个人文件以及 `manifest.toml` 声明保留的文件（如 `monitor.kdl`）在停用时自动收存至 `~/.local/state/laxland/vault/<插件>/`，重新开启时自动捞回；停用绝不背地卸载系统软件包。
- **零外部依赖核心**：引擎基于纯 Python 3.11+ 标准库运行（无需任何 `pip` 依赖；系统安装 `python-textual` 时自动开启交互式 TUI 控制面板）。
- **三 WM 统一键位与硬件中立模板**：覆盖 **Niri**、**Umbriel** 与 **Mango** 三套 Wayland 合成器，提供硬件中立的 `input` 模板、统一键位矩阵、**Noctalia V5** 桌面壳与统一截图网关（`~/.config/laxland/scripts/shell-action.sh`）：
  - `Mod + 方向` 切换焦点 · `Mod+Shift + 方向` 移动窗口 · `Mod+Ctrl + 方向` 屏内调整/交换 · `Mod+Shift+Ctrl + 方向` 跨屏甩窗
  - `Mod+1..9` / `Mod+Shift+1..9` 切换与携带工作区 · `Mod+Q` 关闭 · `Mod+C` 居中 · `Mod+F` 最大化 · `Mod+Shift+F` 全屏 · `Mod+A` 星环启动器 · `Mod+~` 浮动终端
  - `Print` / `Mod+Shift+S` 区域截图 · `Ctrl+Print` / `Mod+Ctrl+S` 全屏静默复制 · `Alt+Print` 当前窗口截图（Noctalia 运行时调用冻结框选标注与静默复制，否则自动回退合成器原生截图）
- **全局 Monet 动态取色**：从静态或视频壁纸提取 Material You 色板，经 `noctalia`、`theme` 共享模板与 `gtk-theme` / `qt-theme` / `icons` 插件同步至 GTK3/GTK4、Qt/KDE、终端与托盘图标。

### 内置插件清单（19 个）

| 分类 | 插件 | 主要能力 |
| --- | --- | --- |
| **窗口合成器** | `niri`、`umbriel`、`mango` | 硬件中立 `input` 模板、统一快捷键、槽位形态热切换（`effects` / `glow` / `layout`） |
| **外壳与主题** | `noctalia`、`theme`、`gtk-theme`、`qt-theme`、`icons`、`wallpapers` | Noctalia V5 顶栏/通知/星环工具、GTK3/GTK4 `@media` 与 Qt/KDE 动态取色模板、图标与光标覆写层 |
| **桌面与应用** | `nautilus`、`mpv`、`fcitx5-rime`、`greeter`、`xdg-desktop-portal` | `nautilus` 顶层「在 `<终端>` 中打开」Python 扩展与视频缩略图；`mpv` 集成 `uosc`/`memo`/`thumbfast` 与动态配色；Fcitx5 + NyxMellow 皮肤 + 雾凇拼音；Noctalia 登录器；Wayland Portals |
| **终端与开发** | `fish`、`kitty`、`starship`、`fastfetch`、`zed` | `fish` 统一 `proxy {on\|off\|status}` 工具链、`laxhelp` 速查、`fzf`/`eza`/`yazi` 助手与 Fisher 插件；`kitty` `Ctrl+滚轮` 缩放、透明形态切换与 `Maple Mono NF CN` → `JetBrains Mono` 自动字体回退 |

### 多发行版支持矩阵

| 发行版 | 包管理后端 | 支持范围与说明 |
| --- | --- | --- |
| **Arch Linux**（及衍生版） | `pacman` + AUR 助手（`paru` / `yay` / `shelly`） | 全部 19 个插件可用；本地 Arch 打包配方见 [packaging/README.md](packaging/README.md)。 |
| **Ubuntu**（26.04 基线） | `apt-get` / `dpkg` | 核心插件、`niri`、`noctalia`、`greeter`、`nautilus`、`mpv`、`fcitx5-rime`、`fish`、`kitty`、`starship`、`fastfetch`、`zed` 及主题/图标均已适配。启用 `niri` / `noctalia` / `noctalia-greeter` 前需自行配置兼容 APT 源，并按需准备手动字体、`adw-gtk3`、`rime-ice` 与 `zed`。`umbriel` 与 `mango` 标记为暂不支持。 |
| **Fedora**（传统可变 `dnf`/`dnf5` >= 44 稳定版） | `dnf` / `dnf5` + `rpm` | 仅支持官方维护期内的传统可变稳定版（**拒绝 43 及以下 EOL、Rawhide 及 OSTree/Atomic/bootc 不可变变体**；Fedora 44 需启用 `updates` 源获取 `niri >= 26.04` 与 Noctalia V5）。内置 **RPM Fusion 与 Terra 交互式预检**——按层探测缺失第三方源（多媒体/`mpv`/`ffmpegthumbnailer` 走 RPM Fusion Free，官方源与 RPM Fusion 均缺失的桌面包走 Terra），展示受影响插件与确切的 `sudo dnf install` 命令，**绝不静默修改系统源配置**，仅在用户确认后才执行启用。`umbriel`、`mango` 与 `greeter` 标记为暂不支持。 |

完整逐插件依赖表与平台注意事项见 [多发行版兼容](llms-wiki/distro-compatibility.md)。

## 环境准备

- **Linux**，具备 **Python 3.11+**、`git` 与普通非 root 用户（`laxland` 拒绝以 `root` 身份运行）。
- **默认 XDG 目录布局**（`~/.config`、`~/.cache`、`~/.local/share`、`~/.local/state`）；自定义 `XDG_*` 根目录会在写入前被拦截。
- **各发行版前置源**：
  - **Arch**：官方源 + 任一 AUR 助手（`paru` / `yay` / `shelly`，供 AUR 插件使用）。
  - **Ubuntu**：如需启用 `niri` / `noctalia` / `noctalia-greeter`，请提前配好对应 APT 源。
  - **Fedora >= 44**：传统 `dnf`/`dnf5` 系统并启用 `updates` 源；可选 RPM Fusion / Terra 会在预检阶段交互式询问。

## 快速开始

克隆仓库并运行一次性引导脚本：

```bash
git clone --depth 1 https://github.com/Laxpud/LaxLand.git ~/LaxLand
cd ~/LaxLand && ./install.sh
```

或使用在线一次性引导：

```bash
curl -fsSL --connect-timeout 10 https://raw.githubusercontent.com/Laxpud/LaxLand/main/install.sh | bash
```

引导完成后，`laxland` 会链接至 `~/.local/bin/laxland`（Arch 用户也可在仓库内用 `packaging/PKGBUILD` 本地执行 `makepkg -si` 安装系统包）。

### 常用命令与安全回滚

```bash
laxland                        # 打开交互式 TUI 控制面板
laxland list                   # 查看全部 19 个插件的开关状态与当前形态
laxland on <插件>              # 披露依赖包、原子部署并启用插件
laxland off <插件>             # 将 __custom__/preserve 存入 Vault 并抹净受管文件
laxland use <插件> <形态>      # 切换形态（如 kitty transparent、niri 槽位 glow）
laxland doctor                 # 检查 Synced/Drifted/Ghost 对账状态、字体与系统体检
laxland snapshot "调整前存档"  # 创建带备注的配置快照（滚动保留最近 30 份）
laxland rollback               # 回滚到历史快照（加 --keep-custom 可保留自定义文件）
laxhelp                        # 在 Fish 中查看快捷键与常用命令速查
```

> [!NOTE]
> 请将个人定制放进文件名或目录名包含 `__custom__` 的条目（如 `__custom__.kdl`、`__custom__.conf`），或写入 `monitor.kdl` 等保留文件。更新与形态切换都不会覆盖它们。

## 更多文档

| 文档 | 内容 |
| --- | --- |
| [多发行版兼容](llms-wiki/distro-compatibility.md) | Arch / Ubuntu / Fedora 全量适配矩阵、Fedora RPM Fusion 与 Terra 预检及注意事项 |
| [CLI 命令手册](llms-wiki/operation-map.md) | 全部 `laxland` 动词与子命令参考 |
| [形态机制](llms-wiki/forms.md) | 整型形态、槽位轴（`effects` / `glow` / `layout`）与用户私有形态 |
| [文件保留契约](llms-wiki/file-preservation.md) | `__custom__` Dunder 协议、`preserve` 与 XDG 边界 |
| [架构总览](llms-wiki/overview.md) | 仓库地图、引擎分层与完整技术 Wiki 索引 |
| [变更记录](CHANGELOG.md) | 版本发布与独立分支修改历史 |
| [路线图](ROADMAP.md) | 当前推进里程碑与实机验收清单 |

## 参与贡献

欢迎在 [Laxpud/LaxLand](https://github.com/Laxpud/LaxLand) 提交使用反馈、Issue 或 PR。日常开发在 `dev` 分支（或短期 `feat/*` / `fix/*` 分支）进行，`main` 保持稳定发布态。提交改动前请先阅读 [AGENTS.md](AGENTS.md) 了解架构不变量与定向验证命令。

## 许可证与上游致谢

LaxLand 基于 **GNU General Public License v3.0（`GPL-3.0-only`）** 开源发布，完整许可文本见根目录 [LICENSE](LICENSE)。随仓默认壁纸 `plugins/wallpapers/lawson_fuji.webp` 来源自 Wallhaven，不包含在代码许可证范围内；第三方图标资产来源与许可证见 [plugins/icons/SOURCES.md](plugins/icons/SOURCES.md)。

**上游归属与修改声明（GPL-3.0 §5(a)）：**
- LaxLand 是基于 **[ech678/Nyxuri](https://github.com/ech678/Nyxuri)**（原作者 **Echoes678** 及其[贡献者](https://github.com/ech678/Nyxuri/graphs/contributors)）独立演进的 GPL-3.0 衍生项目与多发行版硬分叉。
- 自 **2026-12** 起由 **Laxpud** 独立修改维护：移除上游自研 Quickshell 桌面（`Nyxuri Shell`），完成全栈 `LaxLand` / `laxland` 重命名，扩展 Arch / Ubuntu / Fedora 多发行版适配（含 Fedora RPM Fusion 与 Terra 交互式预检），统一 Niri / Umbriel / Mango 快捷键与硬件中立输入模板，中性化主题与图标覆写插件，并新增独立的 `nautilus` 与 `mpv` 插件。完整变更历史见 [CHANGELOG.md](CHANGELOG.md)。

**生态灵感与参考项目：**
- [Noctalia](https://github.com/noctalia-dev/noctalia) · [RanXOM/glassy-niri](https://github.com/RanXOM/glassy-niri) · [SHORiN-KiWATA/shorin-niri](https://github.com/SHORiN-KiWATA/shorin-niri) · [sanweiya/fcitx5-mellow-themes](https://github.com/sanweiya/fcitx5-mellow-themes) · [StarWhiteIsBusy/Round-Simple-Fcitx5-Skin](https://github.com/StarWhiteIsBusy/Round-Simple-Fcitx5-Skin)

---

<div align="right">
  <a href="#readme-top">↑ 返回顶部</a>
</div>
