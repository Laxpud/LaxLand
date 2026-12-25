# Changelog

此文件记录 **LaxLand** 每个版本中用户可感知的重要变化。

> **衍生与许可声明**：**LaxLand**（`Laxpud/LaxLand`）是基于 [ech678/Nyxuri](https://github.com/ech678/Nyxuri)（原作者 Echoes678，GPL-3.0）自 **2026-12** 起独立修改维护的多发行版 Linux Wayland 桌面配置，继续以 **GPL-3.0** 协议发布。

格式参考 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)，
版本号遵循 [Semantic Versioning](https://semver.org/spec/v2.0.0.html)。

## [Unreleased]

### Changed
- **更名为 `LaxLand`**：CLI 与包名同步为 `laxland`，配置路径迁至 `~/.config/laxland`，状态与 Vault 目录迁至 `~/.local/state/laxland`，Fish 速查助手改为 `laxhelp`，以避免与上游项目混淆
- **主题与图标插件通用化**：将原个人主题与图标插件整理为 `gtk-theme`、`qt-theme`、`icons`（含光标与托盘图标覆写），去除个人绑定以便直接复用
- **三 WM 键位与硬件中立输入模板统一**：统一 Niri / Umbriel / Mango 窗口移动、工作区与常用快捷键（`Mod` / `Mod+Shift` / `Mod+Ctrl` / `Mod+Shift+Ctrl`、`Mod+Q`/`C`/`F`/`Shift+F`/`A`/`~`），统一 `shell-action.sh` 截图入口，拆分硬件中立的 `input` 模板（`niri/input.kdl`、`mango/input.conf`），个人鼠标灵敏度改由 `__custom__` 覆盖
- **Fish 与 Kitty 配置更新**：Fish 集成 `proxy {on|off|status}` 工具链、`fzf`（`bat`/`batcat`/`cat -n`）与 `ll`/`la`/`l`/`y` 助手；Kitty 新增 `Ctrl+滚轮` 缩放与 `Maple Mono NF CN` → `JetBrains Mono` 自动字体回退（同步接入 `laxland doctor` 检查）
- **Zed 默认配置精简**：移除 `LXGW WenKai Mono` 回退字体，默认设置 `terminal.font_size: 16.0` 与 `soft_wrap: "editor_width"`
- **文档整理**：更新双语 `README.md` / `README.zh-CN.md`、`AGENTS.md`、`ROADMAP.md` 与 `docs/` 索引，清理过时的上游文档引用

### Added
- **独立 `nautilus` 插件**：提供 Arch / Ubuntu / Fedora 依赖声明（含 `ffmpegthumbnailer` 视频缩略图）、顶层右键「在 `<终端>` 中打开」Python 扩展与目录 MIME 默认关联（关闭插件时由 Vault 干净撤回）
- **Nautilus 右键新建文件模板**：启用 `nautilus` 插件时自动写入常用新建模板（`File`、`Text.txt`、`Markdown.md`、`Table.csv` 与最小 OOXML 格式的 `Office Document.docx` / `Office Presentation.pptx` / `Office Spreadsheet.xlsx`），保留已有或修改过的用户模板，停用时仅清理未改动的受管模板
- **独立 `mpv` 插件**：整合 `uosc` / `memo` / `thumbfast` / `autoload` 模板、Noctalia 动态配色联动与视频 MIME 默认关联（保留 `__custom__.conf` 与运行时日志）
- **Fedora RPM Fusion + Terra 交互式预检**：在 `laxland doctor` 与装包前按层检测缺失的 RPM Fusion Free / Nonfree 与 Terra 源，展示受影响插件与确切启用命令并交由用户确认，不静默修改系统源

### Removed
- 移除上游实验性自研 Quickshell 桌面（`shell/` 及相关文档与测试），统一以 Noctalia V5 作为默认桌面壳
- 移除上游 PR 辅助脚本（`tools/prepare-pr.py`、`.pr-exclude`）与过期的 GitHub Wiki 镜像 `humans-wiki/`
