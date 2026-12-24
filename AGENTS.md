# AGENTS.md

> `Laxpud/LaxLand`（CLI 与包名 `laxland`）的 AI 开发路由与硬边界。开始任务前按下方路由只读本次改动涉及的契约页；完整仓库协作规则见 [llms-wiki/fork-rules.md](llms-wiki/fork-rules.md)。

## 1. 仓库与分支纪律

- **独立仓库定位**：本仓为基于 `ech678/Nyxuri` 独立演进的多发行版 Linux Wayland 桌面插件仓库（GPL-3.0），不再对上游做全库 `git merge`。按需吸收外部配方时走定向 Fork & Trim（单插件拷入 + 补齐多发行版声明），不混入上游引擎重构。
- **双长期分支**：
  - `dev`：日常开发分支；大改动或并行任务从 `dev` 切 `feat/*` / `fix/*` 或隔离 `git worktree`。
  - `main`：稳定发布与对外分享态；**未经用户明确授权禁止直接编辑或推送 `main`**。
- **双仓边界**：通用 Wayland 桌面视觉/会话层归本仓；跨 OS 个人配置、常用软件清单与私有词库归 `Laxpud/dotfiles`，同一文件路径绝不双管（跨层微调一律落进 `__custom__`）。

## 2. 真值分工与改动路由

- **真值分工**：运行时行为与实现细节以源码（`laxland/` + `plugins/`）和契约测试（`tests/`）为准；架构契约与设计决策以 [llms-wiki/llms.txt](llms-wiki/llms.txt) 为准；推进状态只在 [ROADMAP.md](ROADMAP.md)。
- **改动范围 ➔ 必读 Wiki 契约**：

| 改动范围 | 必读 Wiki 契约 | 最小定向验证 |
| --- | --- | --- |
| 部署引擎 / 插件模型 (`laxland/deploy/`, `plugins/`) | [overview.md](llms-wiki/overview.md), [plugin-model.md](llms-wiki/plugin-model.md), [file-preservation.md](llms-wiki/file-preservation.md) | `python3 -m unittest tests/deploy/test_deploy.py tests/test_plugin_model.py` |
| 部署事务 / 状态校验 (`laxland/deploy/engine.py`, `laxland/state/`) | [plugin-model.md](llms-wiki/plugin-model.md), [state-ops.md](llms-wiki/state-ops.md) | `python3 -m unittest tests/kernel/test_transaction.py tests/state/` |
| 系统环境与多发行版供给 (`laxland/system/`) | [manifest-schema.md](llms-wiki/manifest-schema.md), [distro-compatibility.md](llms-wiki/distro-compatibility.md) | `python3 -m unittest discover -s tests/pkg -q` |
| CLI 入口与编排 (`laxland/cli.py`, `laxland/deploy/workflows.py`) | [operation-map.md](llms-wiki/operation-map.md), [manifest-schema.md](llms-wiki/manifest-schema.md) | `python3 -m unittest tests/test_cli.py tests/test_ai_specs.py` |
| 终端 TUI 与提问回退 (`laxland/tui/`, `laxland/system/ask.py`) | [tui-charter.md](llms-wiki/tui-charter.md), [tui-design-system.md](llms-wiki/tui-design-system.md) | `python3 -m unittest discover -s tests/tui -q` |
| 形态机制 (`laxland/deploy/forms.py`) | [forms.md](llms-wiki/forms.md), [plugin-model.md](llms-wiki/plugin-model.md) | `python3 -m unittest tests/deploy/test_forms.py tests/kernel/test_transaction.py` |
| 双语文案 (`laxland/translations.toml`, `laxland/system/i18n.py`) | [i18n.md](llms-wiki/i18n.md), [writing-voice.md](llms-wiki/writing-voice.md) | `python3 -m unittest tests/test_i18n.py` |
| 文档与规划 (`README*.md`, `ROADMAP.md`, `llms-wiki/`) | [docs-charter.md](llms-wiki/docs-charter.md), [vision.md](llms-wiki/vision.md) | `python3 -m unittest tests/test_ai_specs.py` |
| Arch 打包 (`packaging/`) | [packaging/README.md](packaging/README.md), [overview.md](llms-wiki/overview.md) | `python3 -m unittest tests/pkg/test_packaging.py` |
| 变更记录 (`CHANGELOG.md`) | [changelog-spec.md](llms-wiki/changelog-spec.md) | 对照上一标签净变更，保留上游历史原文 |

## 3. 核心架构不变量

1. **物理隔离（零软链接）**：源码 `plugins/` 与 `~/.config/` 物理隔离，只允许通过 `laxland.deploy.atomic:atomic_replace_item` 原子复制，严禁 `ln -s` 进 `~/.config/`。
2. **Dunder 保留协议**：文件名或目录名含 `__custom__` 在更新/切形态时必须保留；按名引用的文件（如 `monitor.kdl`）走 manifest `preserve`。
3. **纯标准库引擎**：`laxland/` 核心坚守 Python 3.11+ 纯标准库（零 `pip` 依赖；`python-textual` 仅为 TUI 软依赖，缺失时优雅降级 CLI）。
4. **权限防御**：`install.sh` 与 `laxland` 拒绝以 `root` 身份运行（`id -u == 0` 直接报错退出）。
5. **模板占位符**：`plugins/` 模板中的 `/home/user` 由部署引擎替换为目标 `$HOME`，禁止硬编码个人路径。
6. **硬件中立**：默认配置不写死特定 GPU 驱动变量，不按 PCI 设备自动改写驱动；WM `input` 模板保持硬件中立，个人灵敏度归 `__custom__`。
7. **配置边界**：不解析改写用户手写配置，优先静态蓝图/原生协议/单用途生成物（见 [config-boundary.md](llms-wiki/config-boundary.md)）。
8. **Fedora 第三方源红线**：绝不静默添加第三方源或修改系统源配置；RPM Fusion / Terra 仅允许通过交互式预检展示受影响包与确切命令，经用户确认后执行。
9. **测试隔离**：所有测试必须使用 `tests/utils.py:TempEnv`，严禁读写宿主机真实 `~/.config` / `~/.local`；外部命令必须断言参数形状（详规见 [testing.md](llms-wiki/testing.md)）。

## 4. 按需验证与权限边界

- **文档改动**：仅改文本且不涉及索引/链接时直接交付；改动链接、索引、`AGENTS.md` 或 `ROADMAP.md` 时运行 `python3 -m unittest tests/test_ai_specs.py`。
- **代码改动**：优先运行 `python3 -m tests.check`（按 `git diff` 自动跑最小定向测试）；仅在重大核心重构或用户要求全量验收时跑全量回归与沙箱部署：
  ```bash
  python3 -m unittest discover -s tests -q
  HOME=$(mktemp -d) python3 -m laxland test
  ```
- **直接执行**：请求范围内的代码与文档修改、只读状态检查、运行对应定向测试。
- **先确认再执行**：`git commit`、`git push`、改写已推送历史、改动 `main` 分支、卸载/删除备份分支或修改宿主机系统级配置（如 `/etc/greetd`、polkit）。
- **完成标准**：定向测试通过；若改动涉及架构契约、CLI 命令、manifest 或多发行版支持，同步更新对应 `llms-wiki/` 页面与 [delayed-decisions.md](llms-wiki/delayed-decisions.md)；根目录 `LICENSE`（GPL-3.0）严禁擅改。
