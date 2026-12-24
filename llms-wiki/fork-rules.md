# 仓库协作与多发行版规则

> `Laxpud/LaxLand`（CLI 与包名 `laxland`）是基于 `ech678/Nyxuri`（GPL-3.0）独立演进的**多发行版 Linux Wayland 桌面插件仓库**（面向个人日常使用与对外公开分享），停止对上游做全库合并；跨平台个人配置、软件供给、个人脚本与 Rime 词库归独立个人仓 `Laxpud/dotfiles`（`chezmoi`），完整边界见 [多平台环境与桌面仓库重构需求](../fork-notes/2026-12-22-env-architecture-requirements.md) 与 [Phase 3 独立改造方案](../fork-notes/2026-12-23-laxland-phase3-plan.md)。通用不变量与测试规范见 [AGENTS.md](../AGENTS.md)、[docs-charter](docs-charter.md)、[writing-voice](writing-voice.md) 与 [testing](testing.md)。

## 分支职责

| 分支 / 远程 | 用途与边界 |
| --- | --- |
| `dev` | 日常开发与自用分支；大改动或并行实验从 `dev` 切短期特性分支（`feat/*`、`fix/*`、`refactor/*`）或隔离 `git worktree` |
| `main` | 稳定可发布与对外分享态；**未经用户明确授权禁止直接编辑或推送 `main`** |
| `origin` | 独立主仓库（`Laxpud/LaxLand`），日常开发与发布推送至此 |
| 历史清理对象 | 早期过渡分支（`laxpud`、`backup/*`、`codex/*`）与只读 `upstream` 远程仅在用户显式确认后清理，期间严禁擅动 |

**禁止对 `dev` 或 `main` 执行全库上游合并**；未来若需借鉴上游或外部社区的新合成器/桌面配方，临时浅克隆后按目录走 Fork & Trim 定向拷入，不引入上游引擎或已裁撤模块。

## 双仓边界与定向抽抄（Fork & Trim）

- **与 `Laxpud/dotfiles` 的职责边界**：
  1. 本仓只管「陌生人也能直接用、且只在 Linux Wayland 桌面生效的视觉/会话层」（含 Niri / Umbriel / Mango / Noctalia / `gtk-theme` / `qt-theme` / `icons` / `nautilus` / `mpv` / `fcitx5-rime` 及含 Linux 桌面美化的终端与编辑器插件）；跨 OS 基础配置、常用软件安装、个人运维脚本、Rime 个人配置与词库归 `Laxpud/dotfiles`。
  2. **同一文件路径绝不双管**：本仓管主配置，个人仓跨层微调一律落进 LaxLand 原生保留的 `__custom__` 槽位。
- **定向抽抄（Fork & Trim）流程**：
  1. 只读比对目标插件或外部配方的文件差异；
  2. 按插件目录拷入并做减法适配，统一归口到 `laxland` 路径、键位矩阵与配置边界；
  3. 补齐 `[platforms.ubuntu]` / `[platforms.fedora]` 声明并跑对应定向单测。

## 自治与先确认边界

- **直接执行**：核对本地/远程 Git 状态、只读检查、请求范围内的代码与文档修改、运行改动对应的定向单测。
- **先确认再执行**：
  - `git commit`、`git push` 或改写已推送历史（rebase / force-push）；
  - 修改 `main` 分支、删除历史分支（`laxpud`、`backup/*`、`codex/*`）或移除远程；
  - 修改宿主机显示管理器、polkit 或其他系统级配置。
- **状态汇报**：Git 操作后分开报告本地分支、远程状态与暂存/提交/推送结果，不把本地操作说成远程已完成。

## 多发行版适配规则

各发行版的包映射、实测坑点与验证状态见 [多发行版兼容](distro-compatibility.md)；适配与后续维护遵守以下规则：

1. **只支持官方维护期内的可变发行版**：不适配 EOL；Fedora 仅支持官方维护期内的传统 `dnf`/`dnf5` 稳定版（F44+），拒绝 EOL、Rawhide 与 `rpm-ostree` / Atomic / `bootc` 不可变系统。
2. **严禁静默引入第三方源**：绝不自动添加 PPA / COPR / Terra / RPM Fusion、导入签名密钥或修改系统源配置。Fedora 涉及 RPM Fusion / Terra 时，只允许通过**交互式预检**（`laxland doctor` 与装包前 preflight）向用户展示缺失源、受影响插件与确切的 `sudo dnf install` 命令，用户明确确认后才执行启用；拒绝时保持系统源只读并清晰报错中止。
3. **显式声明，失败可见**：除无包依赖的纯状态 `runtime` 插件外，非 Arch 插件必须在 `[platforms.<distro>]` 显式声明，禁止回退 Arch/AUR 包名；依赖缺失、版本不兼容或插件不支持时在供给或部署前说明原因并中止，禁止静默跳过。
4. **依赖来源优先级**：发行版官方仓库 > 分层第三方社区源（Fedora 多媒体优先 RPM Fusion，其余缺失桌面包走 Terra）> 特定单包源 > 手动探测（仅限纯数据、字体或轻量单文件）。
5. **验证成本分级**：默认跑改动对应的定向单测（`tests/pkg/`、`tests/deploy/` 等）；仅当包供给、权限、SELinux 或真实 hook 无法靠单测确认时才用隔离容器/VM，不默认执行全套图形实机验收。

## 增量工程约定

- **钩子自治**：桌面外部产物由各插件 `hooks/` 本地自管，状态与归属标记写到 `~/.local/state/laxland/` 下的插件局部文件，禁止重建全局 `owned_outputs.py`。
- **注释与文案语言**：Python 源码、脚本与钩子的注释和 docstring 用简洁英文，只写“为什么”与边界；`llms-wiki/` 与中文正式文档用自然中文并保留规范英文标识符。
- **GPL-3.0 合规**：根目录 [LICENSE](../LICENSE) 保持原样不变；公开文档与变更记录保留上游 `ech678/Nyxuri`（Echoes678）归属及独立修改日期说明。
- **开发记录落位**：阶段调查、架构重构记录与验收档案归入 [fork-notes/](../fork-notes/README.md)（`YYYY-MM-DD-topic.md`，完成后标冻结日期，不替代现行契约）。
