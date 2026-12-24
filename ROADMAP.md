# LaxLand Roadmap

> 全库唯一推进面（硬上限 120 行，进行中 ≤3 项，测试门禁）。
> 分区即状态；持久架构契约见 [llms-wiki](llms-wiki/llms.txt)，独立改造详案见 [Phase 3 方案](fork-notes/2026-12-23-laxland-phase3-plan.md)。

## 进行中

### Step 5：文档收口与仓库切正
- 红线：保留 GPL-3.0 根 `LICENSE` 与上游 `ech678/Nyxuri` 归属；未经确认不动 `main` 与远程分支
- [x] Step 5a：重写 `README.md` / `README.zh-CN.md` / `AGENTS.md` / `ROADMAP.md` / `CHANGELOG.md` 并清理废弃文档与断链
- [ ] Step 5b（需用户确认）：将验收通过的 `dev` 切正为新 `main`，清理历史分支（`laxpud`、`backup/*`、`codex/*`）与 `upstream` 远程

### Fedora 44+ 实机全链路验收（[distro-compatibility](llms-wiki/distro-compatibility.md)）
- 红线：拒绝 EOL / Rawhide / 不可变系统；第三方源仅走交互式预检，禁止静默改源
- [ ] 在 Fedora 44+ 实机按新 README 完成 `laxland` 安装、RPM Fusion + Terra 交互预检与插件 `on/off` Vault 撤回演练
- [ ] 验证 Fedora Niri + Noctalia V5 图形登录会话、深浅主题同步与 `laxland doctor` 体检

## 待验收（实机过目，勾完归档）

- [ ] **三 WM 键位与截图网关**：Niri / Umbriel / Mango 统一移动/工作区键位、硬件中立 `input` 模板与 `shell-action.sh` 截图回退
- [ ] **`nautilus` 与 `mpv` 插件闭环**：Nautilus 右键「在 `<终端>` 中打开」与视频缩略图、`mpv` uosc/memo 动态配色与安全 MIME 撤回
- [ ] **`fish` 与 `kitty` 体验升级**：`proxy {on|off|status}`、`laxhelp`、`Ctrl+滚轮` 缩放与 `Maple Mono NF CN` → `JetBrains Mono` 字体回退及 `doctor` 检查
- [ ] **TUI 交互面板**：裸 `laxland` 四工作区排版、外部工具挂起恢复与缺 `python-textual` 时优雅回退 CLI（[tui-design-system](llms-wiki/tui-design-system.md)）
- [ ] **双机 Rime 云同步演练**：Ubuntu / Fedora 不同 `installation_id` 经坚果云双向合并新词无冲突

## 待办队列

| 项 | 域 | 范围 |
| --- | --- | --- |
| Fedora Greeter 适配 | 发行版 | 验证 Terra `noctalia-greeter`、`_greetd`/`greetd` 用户、SELinux `restorecon` 与 `0750` polkit 回滚钩子 |
| Umbriel 跨发行版跟进 | 合成器 | 跟踪 Ubuntu / Fedora 官方或社区源可用性后再解除 `supported = false` |
| 硬件与多屏实机测试 | 全局 | 核验双屏缩放、高刷 VRR 与多 GPU 环境下的默认中立表现 |
| Arch 打包同步 | 打包 | 视对外发布需要决定是否同步更新独立 `laxland-git` AUR 配方（[packaging/README.md](packaging/README.md)） |

## 归档与挂起

- **已交付（LaxLand Phase 3）**：Step 1（裁撤 Nyxuri Shell 与上游 PR 工具、精简 `zed`）· Step 2（全栈改名 `laxland` 与中性插件 `gtk-theme` / `qt-theme` / `icons`）· Step 3（三 WM 键位与硬件中立 `input`、`nautilus`/`mpv` 插件、`fish`/`kitty` 升级、Fedora RPM Fusion + Terra 交互预检）· Step 4（本机 Ubuntu 切换与 `Laxpud/dotfiles` 防冲突收口），明细见 [Phase 3 方案](fork-notes/2026-12-23-laxland-phase3-plan.md)
- **已交付（上游基线）**：KM0–KM5 / G0–S1 / P0–P5（[roadmap-history](llms-wiki/archive/roadmap-history.md)）· **U1** Ubuntu 26.04 适配（[distro-compatibility](llms-wiki/distro-compatibility.md)）
- **暂缓**：硬件适配 Overlay · 插件服务声明字段（触发条件见 [delayed-decisions](llms-wiki/delayed-decisions.md)）
- **储备（不承诺）**：第三方插件目录站与签名 · 安全 Downdate 体系
