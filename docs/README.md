# LaxLand Docs

> LaxLand 是面向 Arch、Ubuntu 与 Fedora 的模块化桌面插件引擎：
> 插件（`plugins/`）× 引擎（`laxland/`）× 插件控制面（动词面 + TUI 面板）。
> 纯 Python 3.11+ 标准库引擎（零 `pip` 依赖，可选 `python-textual` 开启交互面板）。

本目录是全项目唯一的架构契约、接口参考与设计决策索引：每页一主题、自包含、按需取。
- **真值分工 (Source of Truth)**：运行时行为与实现细节以**源码（`plugins/` + `laxland/`）与契约测试（`tests/`）**为准；本文档库记录**架构契约、接口规范、设计决策与原因意图**。
- 根目录 [AGENTS.md](../AGENTS.md) 仅保留仓库分支纪律、全局不变量、命令路由与按需验证契约。
- 文档体系自身的规则（真值拓扑、生命周期、命名、链接）见 [docs-charter](tech/docs-charter.md)。

## Reference（接口与配置参考）

- [operation-map](reference/operation-map.md): 全部 CLI 命令目录（23 键：插件动词 + 领域动词 + `enable`/`disable` + `help`）
- [manifest-schema](reference/manifest-schema.md): `manifest.toml` 字段参考（`target` `~/` / `morphology` / `[platforms.<distro>]`）、插件钩子契约、`optional` 轴与 `optdepends`、声明式边界

## Architecture & Technical Specs (`tech/`)

- [overview](tech/overview.md): 一页仓库地图——文件树即架构、三概念叠加、运行时拓扑速览、真值分工
- [vision](tech/vision.md): 五条简洁标准（透明/主权/包容/轻盈/自然）与桌面插件引擎终态哲学
- [plugin-model](tech/plugin-model.md): 插件模型、引擎架构（`laxland/`）、正交状态机、merge 共享生活区、纯文件 Vault、极简 manifest 契约、深层防御与路径术语表
- [forms](tech/forms.md): 形态轴（整型轴 + 槽位轴）、`use` 动词、状态单真相、防覆写自愈、写时序铁律、原子写
- [file-preservation](tech/file-preservation.md): Dunder `__custom__` walk + manifest `preserve`（两套刻意不合并）与 XDG 根目录边界
- [config-boundary](tech/config-boundary.md): 全局配置边界宪章——四级优先级、Umbriel 原生覆盖协议、解析回写禁令与多合成器定位
- [state-ops](tech/state-ops.md): 快照生命周期（30 个滚动 prune）与勾选式卸载、执行时序铁律
- [distro-compatibility](tech/distro-compatibility.md): Arch / Ubuntu 26.04 / Fedora 44+ 跨发行版依赖供给总表、Fedora 交互预检与实测坑点
- [i18n](tech/i18n.md): 双语文案引擎（`msg`/`text` 协议）、宏变量替换与 `translations.toml` 契约
- [delayed-decisions](tech/delayed-decisions.md): 留待触发条件的事项、多合成器债务登记、被拒绝的规则

## Guidelines & Standards (`tech/`)

- [docs-charter](tech/docs-charter.md): 文档宪章——真值拓扑、生命周期、命名与链接门禁（本体系唯一规则源）
- [writing-voice](tech/writing-voice.md): 文案风格、去 AI 味、清楚自然的人格语调
- [changelog-spec](tech/changelog-spec.md): Changelog 规范、真实净变更原则与中间态 Bug 拦截
- [tui-charter](tech/tui-charter.md): 宏观 TUI 设计宪章、减法降噪、控制感与 Pre-flight 清单
- [tui-design-system](tech/tui-design-system.md): TUI 视觉契约——常驻四工作区单实例、纯纵向左脊、跟随终端 16 色、单宽符号、空间与断点
- [testing](tech/testing.md): 测试策略与形状、`TempEnv` 隔离、mock 层级、测试镜像树
- [fork-rules](tech/fork-rules.md): `Laxpud/LaxLand` 独立桌面仓规则——`dev`/`main` 分支职责、双仓边界、可选 Fork & Trim 抽抄与多发行版适配红线
- [roadmap](../ROADMAP.md): 全库唯一演进路线与活跃待办

## Upstream（外部参考，冻结）

第三方上游协议与生态资料，只作协议考据，不构成 LaxLand 契约；本区免内容重写。

- [noctalia/](upstream/noctalia/00_INDEX.md): Noctalia v5+、Noctalia Greeter 与 Umbriel 上游参考文档集

## Archive（历史档案，冻结）

已完成阶段的明细台账与历史排障/架构冻结记录，只进不改；现行契约请勿在此查找。

- [archive/README.md](archive/README.md): 冻结历史档案唯一目录索引（收录冻结架构页、Noctalia 主题排障记录与 `fork-notes/` 历史方案）
- [roadmap-history](archive/roadmap-history.md): 全局路线历史全景、阶段 0–3、主线 KM0–KM5 与已执法退役清单存档
