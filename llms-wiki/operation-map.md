# Operation Map — 全部 CLI 命令

> 命令分发在 `laxland/cli.py` 的 `COMMANDS` dict。退出码自动传播。
> `COMMANDS` 包含 23 键（20 活动词 + `enable`/`disable` 长动词 + `help`）；旧命令别名与 `nyxniri` 兼容层均已退役。
> `install.sh` 仅作一次性引导（无参数透传，常驻入口 = `laxland/launcher.sh`）。
> 裸 `laxland`（tty）在进程内交接 Textual 面板（`laxland/tui/`）；缺少 `python-textual` 时先询问是否直接安装，拒绝或失败则回退行式动词模式。

## 插件动词（生命周期契约见 [plugin-model](plugin-model.md) §5；第三方落位见 [manifest-schema](manifest-schema.md)）

| 命令 | 干啥 |
|---|---|
| `list [plugin] [--json]` | 插件全景（开关状态 × 当前形态），或单个插件详情（manifest 声明 × 账本记录 × 对账态）；`--json` 输出含第三方来源元数据 |
| `on <plugin> [--form <name>]`（等价 `enable`） | 启用插件：依赖闭包披露 → 缺失包披露确认（Arch/Ubuntu/Fedora 分流，Fedora 按需触发 RPM Fusion / Terra 交互预检）→ 事务落账 |
| `off <plugin> [--cascade]`（等价 `disable`） | 停用插件：反向依赖强阻断（显式 `--cascade` 才级联）→ 自定义入 Vault → 实机抹白；报告列明幸存外部文件与保留的包 |
| `use <plugin> [list\|<name>\|save <name>\|edit <name>\|delete <name>\|slots\|slot <axis> <name>]` | 形态动词：整型形态轴裸值直切，`slot` 子动作切槽位轴，`save`/`edit`/`delete` 管用户私有形态 |
| `repo <list\|add\|edit\|remove\|enable\|disable\|refresh\|browse>` | 插件仓库管理：订阅/编辑/启停/删除 Git 合集仓或本地只读目录，按 5 分钟 TTL 刷新镜像缓存并离线浏览索引 |
| `add <git-url[#subpath]\|local-dir\|repo/plugin> [--path <subpath>] [--ref <branch>] [--enable]` | 安装第三方插件：支持直填 URL/本地目录、合集仓 `#subpath`/`--path`、`--ref` 分支与已缓存仓库 `<repo>/<plugin>` 解析；落位 `~/.local/share/laxland/plugins/<id>/` → 校验即加载 → 来源记账；默认停用，`--enable` 顺带走 `on`；绝不执行包内代码、无 hook、无 sudo |
| `remove <plugin> [-y]` | 移除第三方插件（仅第三方，官方拒绝）：停用 → 非原始目录时间戳备份到 `data_dir/trash/`、纯净 git 树直接删除 → 账本痕迹全抹 |
| `update <plugin> [-y] \| --check [<plugin>] [--json] \| --all [-y] [--json]` | 更新第三方插件（仅带 git 来源者）：`--check` 非破坏性检查；`--all` 批量更新；拒绝非 fast-forward，校验失败自动回退 |
| `doctor [plugin]` | 插件三态对账（`Synced` / `Drifted` / `Ghost`）；无参时在对账表后附加系统体检段（合成器、Noctalia、壁纸、Kitty 字体与 Fedora 第三方源只读探测） |

切换前披露、切换后交报告是产品定论：`plan_on` / `plan_off`（只读）供界面披露，写入只走 `engine.plugin_on` / `plugin_off` 唯一事务路径。第三方生命周期编排住 `laxland/deploy/sources.py`；`update` 按参数分派——带位置参数（插件 id）为第三方插件更新，无参旗标路径为引擎自更新。

## 系统与领域动词

| 命令 | 干啥 |
|---|---|
| `install [full\|config]` | 整装流水线（配置 + 壁纸插件 + 钩子重放） |
| `update [--deploy\|--force\|--no-deploy] [--local\|--to <tag\|commit>]` | 拉新版本 + 按需重部署；`--to` 锁到指定版本（system 模式提示 pacman）；`--local` 基于当前本地检出重部署已启用插件；`--deploy` 非交互按 `carry` 重部署；`--force` 采纳模板侧。带插件 id 时改走第三方插件更新 |
| `use <plugin> …` | 见上「插件动词」表（形态轴唯一入口） |
| `theme [toggle\|dark\|light\|sync\|status]` | 原生切换/同步深浅主题（纯 Python 调度 gsettings、GTK `settings.ini`、Noctalia IPC 与 Kitty 信号） |
| `shell [get\|set noctalia\|switch\|restart\|status]` | 查看、同步或硬重启当前 Noctalia 桌面外壳（锁屏与无 Wayland 会话拒绝重启） |
| `deps [core]` | 核心依赖勾选单（插件装包统一走 `on <plugin>`） |
| `pkg <install\|upgrade\|remove\|search\|info\|installed>` | 包管理直通（Fish 与安装器共用，自动路由 pacman/apt/dnf） |
| `clean [-n] [--only <任务>]` | 缓存清理；`-n` 只预览，Fish 的 `clean` 指向此入口 |
| `snapshot [note\|list\|delete [index]]` | 存档当前配置 / 列出 / 删除快照 |
| `rollback [index] [--keep-custom]` | 从存档恢复（`--keep-custom` 保留当前 `__custom__` 文件） |
| `uninstall [--all\|standard\|restore\|purge]` | 卸载（勾选式或直达指定范围） |
| `bug` | 导出诊断报告 |
| `test` | 开发者沙箱部署测试（`HOME=$(mktemp -d) python3 -m laxland test`） |
| `help` | 用法 |

`update` 的重启一律 `os.execve` 回常驻启动器 `laxland/launcher.sh`（`env.exec_cli`）——确保 repo / standalone 模式下模块路径稳定。

## 已退役命令（调用即 unknown command）

- 早期别名：`deploy`、`backup`、`restore`、`purge`、`recommended`、`apps`、`wp`、`wallpapers`、`report`、`-h/--help`、`preset`、`deps apps`，以及旧入口 `nyxniri` / `NYXNIRI_*` 与 `nyxuri` / `NYXURI_*` 均已退役；统一使用 `laxland` 与 `LAXLAND_*`。
