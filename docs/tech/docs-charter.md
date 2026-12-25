# 文档宪章 (Docs Charter)

> 本页是全库文档体系的唯一规则源：真值拓扑、生命周期、文档类型、命名与链接门禁。
> 文风与措辞见 [writing-voice](writing-voice.md)，本页只管结构与流程；规则变更先改本页，再让门禁跟上。

## 真值拓扑

| 层 | 内容 | 位置 | 维护义务 |
| --- | --- | --- | --- |
| L0 | 运行与测试事实 | 源码（`laxland/` `plugins/`）+ `tests/` | 唯一事实。文档引用它，永远不是相反 |
| L1 | 行为契约与改动路由 | [AGENTS.md](../../AGENTS.md)（+ `CLAUDE.md` `@AGENTS.md` 引入） | 常驻保鲜；`<150` 行（测试门禁） |
| L2 | 架构知识与演进状态 | `docs/README.md`、`docs/reference/`、`docs/tech/` + 根 [ROADMAP.md](../../ROADMAP.md) | 活区。受链接与索引门禁约束 |
| L3 | 外部参考与历史 | `docs/upstream/`、`docs/archive/`（含 `docs/archive/fork-notes/`） | 冻结历史原文与上游参考，各自单索引归口（`docs/archive/README.md`、`docs/upstream/noctalia/00_INDEX.md`、`docs/archive/fork-notes/README.md`）；仅在路径迁移或归档裁剪时做机械链接修复，不重写历史正文 |

**单一权威规则**：每个事实有且仅有一个权威层，其余位置只链接、不复述。
状态只在 `ROADMAP.md`；契约只在 `docs/`（`reference/`、`tech/`）与 `AGENTS.md`；历史只在 `docs/archive/`。
两处独立维护同一事实即口径漂移，是本体系的头号违例。

## 生命周期（自我熵减）

知识只向上沉淀，历史只向后冻结，活区面积有界：

1. **压缩**：ROADMAP 阶段完成 → 台账只留一句话摘要 + 链接；明细追加至 [roadmap-history](../archive/roadmap-history.md)（追加式，不改旧行）。
2. **冻结**：时点审计、历史排障记录、已裁撤模块方案 → 对应 `docs/archive/`（或 `docs/archive/fork-notes/`），由各自 `README.md` 单点索引，不向 `docs/README.md` 逐文件平铺。保留原文，不追认现状；若文件移动或删除导致断链，仅机械修正或去链化。
3. **裁决回写**：会话达成的架构裁决、落选方案与挂起项，当轮回写 ROADMAP 简表与 [delayed-decisions](delayed-decisions.md)——聊天记录不是存储。挂起/暂缓必须带触发条件，无触发条件的挂起视为待清理对象。
4. **动态工单**：实机 bug 与单次开工的讨论/PR 闭环按需走 GitHub Issues；长期架构定案仍随提交写回 `docs/`，保证离线可读。

## 文档类型与最小结构

- **参考与契约页**（`docs/reference/` 与 `docs/tech/`）：不变量 + 原因 + 验收方式。首行有一句定位声明（`> 本页是…，以…为准`）。
- **索引页**（[docs/README.md](../README.md)）：一行一条目 = 名称、相对路径、一句话职责。全库唯一。
- **台账页**（变焦式 [ROADMAP.md](../../ROADMAP.md)）：全库 ≤120 行，分区即状态（`进行中` / `待验收` / `待办队列` / `归档与挂起`）；`进行中` ≤3 项，每项展开 1 行红线与原子 `[ ]`/`[x]` 步骤（≤12 行），`待验收` 逐条可勾。
- **归档页**：文件头注明冻结日期与背景；正文保持历史原貌，不追认现状。
- **生成物**：文件内注明生成器与再生成命令；不手改生成结果。

## 命名与链接

- 文件名 kebab-case；`docs/` 下子目录按职责语义分区：`reference/`（接口与配置参考）、`tech/`（架构契约与规范）、`upstream/`（外部参考）、`archive/`（历史档案与 `fork-notes/`）。
- 代码目录内的 README 只承担「本目录是什么 + 来源/许可证/使用说明」，不维护第二份全局架构契约；契约一律上收 `docs/` 并索引。
- 活区相对链接必须可解析且锚点有效，反引号中的仓库源码路径必须真实存在；`docs/README.md` 保持双向闭包（每个活页被索引，每个索引项存在，由 `tests/test_ai_specs.py` 门禁守护）。

## 门禁

- **纯文档修改无需跑全量引擎测试或沙箱部署**；仅当修改涉及活区相对链接、索引闭包、`AGENTS.md`/`ROADMAP.md` 预算或 `.agents/` Harness 时，运行秒级文档契约门禁：
  ```bash
  python3 -m unittest tests/test_ai_specs.py
  ```
- 改动架构契约、命令或 manifest 时，同步对应文档页与 ROADMAP 台账（见根 [AGENTS.md](../../AGENTS.md) 路由表）。
