# LaxLand Roadmap

> 全库唯一推进面（硬上限 120 行，进行中 ≤3 项，测试门禁）。
> 分区即状态；持久架构契约见 [docs](docs/README.md)，独立改造详案见 [Phase 3 方案](docs/archive/fork-notes/2026-12-23-laxland-phase3-plan.md)。

## 进行中

### Fedora 44+ 实机全链路验收（[distro-compatibility](docs/tech/distro-compatibility.md)）
- 红线：拒绝 EOL / Rawhide / 不可变系统；第三方源仅走交互式预检，禁止静默改源
- [x] 修复 Fedora 实机 TUI 启动与缺包引导两项缺陷：`ensure_textual()` 在 `python3 -I -S` 下补齐 `rpm_prefix` 路径、缺包安装与提示按平台映射 `python3-textual`（详情见 [distro-compatibility](docs/tech/distro-compatibility.md)）
- [ ] 修复启用 `pam_fprintd` 指纹认证时 TUI `ensure_sudo()` 超时误报失败的问题，并清理 `fcitx5-rime` 描述中的 Arch / AUR 硬编码（见 [distro-compatibility](docs/tech/distro-compatibility.md)）
- [ ] 复核 Terra 45 已有包并推进适配：验收 `umbriel 1.1.0` 与 `mangowm 0.19.21` 配置兼容性，按结果解除 `supported = false` 或更新原因（见 [distro-compatibility](docs/tech/distro-compatibility.md)）
- [ ] 修复 TUI 失败态与默认源问题：启用被 `unsupported` 阻断时不再误显绿勾 `✓`、支持 `reason` 双语提示，并移除 404 的默认 `laxland-plugins` 仓（见 [distro-compatibility](docs/tech/distro-compatibility.md)）
- [ ] 跟进 Fedora 实机字体与体检细节：评估纳入 `rsms-inter-fonts` 解决 Noctalia 字体回退，并评估 `laxland doctor` 探测历史 Niri 竞争服务（如 DMS 残留）（见 [distro-compatibility](docs/tech/distro-compatibility.md)）
- [ ] 在 Fedora 44+ 实机按新 README 完成 `laxland` 安装、RPM Fusion + Terra 交互预检与插件 `on/off` Vault 撤回演练
- [ ] 验证 Fedora Niri + Noctalia V5 图形登录会话、深浅主题同步与 `laxland doctor` 体检

## 待验收（实机过目，勾完归档）

- [ ] **三 WM 键位与截图网关**：Niri / Umbriel / Mango 统一移动/工作区键位、硬件中立 `input` 模板与 `shell-action.sh` 截图回退
- [ ] **`nautilus` 与 `mpv` 插件闭环**：Nautilus 右键「在 `<终端>` 中打开」与视频缩略图、`mpv` uosc/memo 动态配色与安全 MIME 撤回
- [ ] **`fish` 与 `kitty` 体验升级**：`proxy {on|off|status}`、`laxhelp`、`Ctrl+滚轮` 缩放与 `Maple Mono NF CN` → `JetBrains Mono` 字体回退及 `doctor` 检查
- [ ] **TUI 交互面板**：裸 `laxland` 四工作区排版、外部工具挂起恢复与缺 `python-textual` 时优雅回退 CLI（[tui-design-system](docs/tech/tui-design-system.md)）
- [ ] **双机 Rime 云同步演练**：Ubuntu / Fedora 不同 `installation_id` 经坚果云双向合并新词无冲突

## 待办队列

| 项 | 域 | 范围 |
| --- | --- | --- |
| Fedora Greeter 适配 | 发行版 | 验证 Terra `noctalia-greeter`、`_greetd`/`greetd` 用户、SELinux `restorecon` 与 `0750` polkit 回滚钩子 |
| Umbriel 跨发行版跟进 | 合成器 | 跟踪 Ubuntu 官方或社区源可用性后再解除 Ubuntu 侧 `supported = false`（Fedora Terra `1.1.0` 已纳入上方实机验收） |
| 硬件与多屏实机测试 | 全局 | 核验双屏缩放、高刷 VRR 与多 GPU 环境下的默认中立表现 |
| Arch 打包同步 | 打包 | 视对外发布需要决定是否同步更新独立 `laxland-git` AUR 配方（[packaging/README.md](packaging/README.md)） |

## 归档与挂起

- **已交付（LaxLand Phase 3）**：Step 1（裁撤 Nyxuri Shell 与上游 PR 工具、精简 `zed`）· Step 2（迁移为 `laxland` 命令行与配置目录，整理通用插件 `gtk-theme` / `qt-theme` / `icons`）· Step 3（三 WM 键位与硬件中立 `input`、`nautilus`/`mpv` 插件、`fish`/`kitty` 升级、Fedora RPM Fusion + Terra 交互预检）· Step 4（本机 Ubuntu 切换与 `Laxpud/dotfiles` 防冲突收口）· Step 5（重写文档、独立发布 `Laxpud/LaxLand`、`dev` 切正为 `main` 并归档原仓库），明细见 [Phase 3 方案](docs/archive/fork-notes/2026-12-23-laxland-phase3-plan.md)
- **已交付（上游基线）**：KM0–KM5 / G0–S1 / P0–P5（[roadmap-history](docs/archive/roadmap-history.md)）· **U1** Ubuntu 26.04 适配（[distro-compatibility](docs/tech/distro-compatibility.md)）
- **暂缓**：硬件适配 Overlay · 插件服务声明字段（触发条件见 [delayed-decisions](docs/tech/delayed-decisions.md)）
- **储备（不承诺）**：第三方插件目录站与签名 · 安全 Downdate 体系
