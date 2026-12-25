# Overview — 一页仓库地图

> LaxLand 是面向 Arch、Ubuntu 与 Fedora 的模块化桌面插件引擎：
> 插件（`plugins/`）× 执行与状态（`deploy/` · `state/` · `system/`）× 控制面（动词面 + TUI 面板）。
> 本页是文件树与分层的一页地图；插件模型契约见 [plugin-model](plugin-model.md)。

## 精神

三条原则（详见 [vision](vision.md)）：**秩序**（每层职责明确）、**做减法**（一个机制能覆盖两处就用一个）、**无熵**（零 `pip` 依赖，纯 Python 3.11+ 标准库）。

## 仓库地图

```
LaxLand/
├─ laxland/           引擎（分工正交的 4 大目录）
│   ├─ deploy/        部署与蓝图：atomic（原子置换+Dunder）· catalog（蓝图发现与依赖排序）·
│   │                 engine（部署执行流与安全网）· forms（形态机制）·
│   │                 workflows（install/update 整装编排 + 组件选择）·
│   │                 repos（插件仓库订阅与镜像索引）·
│   │                 manifest · templates · sources · deploy · hardware
│   ├─ state/         状态与快照：store（state.json 状态存储）· backup（快照）· uninstall（清理）
│   ├─ system/        系统与桌面集成：env（环境+XDG 布局校验+进程锁+日志）· i18n（双语引擎）·
│   │                 platform（Arch/Ubuntu/Fedora 探针、依赖解析与 Fedora RPM Fusion/Terra 预检）·
│   │                 pkg（包管理器与依赖检测）· greeter（Ubuntu Greeter 校验）· net（网络与镜像下载）·
│   │                 compositors（Niri/Umbriel/Mango 合成器契约）· theme（深浅主题）·
│   │                 kitty_font（Kitty 字体探测与回退配置）·
│   │                 shell（Noctalia 运行时管理与网关同步）· doctor（体检诊断）· clean（缓存清理）·
│   │                 ask（提问 seam：无面板时给默认值、y/n 走 readline）· steps/width（报告与排版）
│   ├─ tui/           Textual 交互面板（软依赖 python-textual；裸 laxland 交接至此）
│   ├─ data/          引擎随附静态数据与网关脚本（session-shell.sh、shell-action.sh）
│   └─ cli.py · translations.toml（双语文案）· launcher.sh
├─ plugins/           蓝图 · 19 目录 = 19 真插件
│                     （niri / umbriel / mango / noctalia / theme / gtk-theme / qt-theme / icons /
│                      xdg-desktop-portal / greeter / fcitx5-rime / nautilus / mpv /
│                      fish / kitty / starship / fastfetch / zed / wallpapers）
├─ tests/             镜像源码树：deploy/ pkg/ state/ desktop/ installer/ kernel/ tui/ tools/ + 顶层契约测试
├─ packaging/         Arch PKGBUILD + gen-deps.py（depends=python，optdepends 自动汇聚）+ .install 提示
├─ docs/              文档库：README 索引、reference/ 参考、tech/ 架构契约、upstream/ 上游参考与 archive/ 历史档案
└─ install.sh         一次性引导（无参数透传；常驻入口 = laxland/launcher.sh）
```

各目录分工：`deploy` 管文件置换与部署执行；`state` 管状态记录与快照；`system` 管进程环境、包供给、双语、合成器与桌面副作用；`tui` 管终端交互；`data` 存引擎静态数据；`packaging` 是 Arch 本地打包工具不进运行时。插件装包统一走 `laxland on <plugin>` 单路径。

## 三个概念（用户面）

```
默认 config  ←  官方/用户形态  ←  __custom__ 文件
（最低）         （中）            （最高，永远赢）
```

- **Configs**：`plugins/<plugin>/` 随仓蓝图，`laxland on <plugin>` 原子部署到实机。
- **Forms**：插件形态变体（整型形态 + 槽位轴；官方住 `plugins/<plugin>/__forms__/`，用户住 `~/.config/laxland/forms/`），机制见 [forms](forms.md)。
- **Customs**：`__custom__` 文件跨更新、跨形态切换保留，见 [file-preservation](file-preservation.md)。

## 生命周期动词与命令入口

`list / on / off / use / add / remove / update / doctor / repo` 是核心插件动词面（`on`/`off` 语义等价 `enable`/`disable`），任何开关只走 `engine` 单一部署事务管线并记录状态（`state.json`）。完整命令目录见 [operation-map](../reference/operation-map.md)。

## 运行时拓扑速览

- **会话启动**：合成器 `spawn-at-startup` → `~/.config/laxland/scripts/session-shell.sh`（启动 Noctalia V5）+ `fcitx5` + 护眼同步。
- **动作与截图网关**：三套合成器（Niri / Umbriel / Mango）统一快捷键 → `~/.config/laxland/scripts/shell-action.sh`（启动器、锁屏、剪贴板、壁纸、三模式截图；Noctalia 在线走冻结框选标注与全屏静默复制，离线自动回退原生截图）；星环启动器与壁纸选择器位于 `plugins/noctalia/tools/`。
- **主题调度**：`laxland theme` 单一写手——gsettings（portal → GTK4/Chromium）、`settings.ini`、Noctalia IPC、Kitty `SIGUSR1` 同步，带 `flock` 并发锁。

## 关联文档索引

- **本地包与插件参考**：[packaging/README.md](../../packaging/README.md) · [plugins/noctalia/README.md](../../plugins/noctalia/README.md) · [plugins/icons/SOURCES.md](../../plugins/icons/SOURCES.md)
- **外部上游参考（冻结）**：[Noctalia v5+ & Umbriel 参考文档集](../upstream/noctalia/00_INDEX.md)
- **历史档案与阶段记录（冻结）**：[历史档案目录](../archive/README.md) · [历史设计与迁移记录](../archive/fork-notes/README.md)

## 真值分工

运行行为以源码（`laxland/` + `plugins/`）与契约测试（`tests/`）为准；架构契约以本技术文档库（索引见 [docs/README.md](../README.md)）为准；阶段状态只在 [ROADMAP](../../ROADMAP.md)；历史在 [archive/](../archive/README.md)（冻结）。文档体系自身的规则见 [docs-charter](docs-charter.md)。
