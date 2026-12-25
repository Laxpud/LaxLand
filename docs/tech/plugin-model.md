# Plugin Model — 插件模型、内核架构与契约

> 本页是 LaxLand 插件模型、内核架构、状态机与 Manifest Schema v2 的唯一权威契约；
> 运行时行为与单测以 `tests/test_plugin_model.py` 为准。

---

## 1. 物理空间三对偶与不变量

系统由三个物理隔离的空间与一条单向中轴连接，互不侵犯：

```
┌────────────────────────────────┐
│   空间 A：源码蓝图 (Blueprint)  │  只读，版本受控，平铺所有插件目录
│   路径：plugins/<plugin>/          │  （永不向此处写入运行时状态）
└───────────────┬────────────────┘
                │
                │  中轴：laxland.deploy.atomic
                │  （哈希比对、原子替换、模板渲染、Dunder/Preserve 继承）
                ▼
┌────────────────────────────────┐       停用归档 (Vault In)       ┌─────────────────────────────────┐
│   空间 B：实机生活区 (Living)   │ ──────────────────────────────► │   空间 C：状态与保险域 (State)   │
│   路径：~/.config/<target>/    │ ◄────────────────────────────── │   路径：~/.local/state/laxland/ │
│   （用户的日常桌面生活环境）    │       启用恢复 (Vault Out)      │   - state.json (运行时状态真相)    │
└────────────────────────────────┘                                 │   - vault/<plugin>/ (自定义备份)  │
                                                                   │   - backups/ (30 个滚动快照)    │
                                                                   └─────────────────────────────────┘
```

### 空间不变量
1. **源码绝对只读**：`plugins/` 永远是只读蓝图。严禁在源码树建软链接，严禁向源码树写状态（插件钩子注入 `PYTHONDONTWRITEBYTECODE=1`，钩子引引擎代码也不得落 `__pycache__`）。
2. **实机白纸洁癖**：未启用的插件在实机 `~/.config/<target>` 必须 100% 抹净，不留任何受管文件或幽灵残留。
3. **心血零丢失**：插件停用时，用户的自定义文件（`__custom__` 与 `preserve`）原样存入空间 C 的 `vault/<plugin>/`；实机还原纯白，心血在归档区有据可查。

---

## 2. 三词法定术语 (The 3 Canonical Primitives)

全库统一且仅承认以下三个词（vision §1 术语纪律，2026-10-31 架构重塑卷定案）：

| 术语 | 英文 | 本质定义 | 物理承载 | 行为边界 |
|---|---|---|---|---|
| **插件** | `Plugin` | 桌面上**一切可独立开关**的原子能力实体。 | `plugins/<plugin>/` 目录 | 拥有独立的生命周期与状态，可声明依赖、文件与形态。 |
| **引擎** | `Engine` | LaxLand 常驻骨架，负责部署、状态与环境（纯 Python 标库）。 | `laxland/{deploy, state, system, tui}` | **引擎不是插件**，不可插件化、不可开关，是承载一切的物理底座。 |
| **manifest** | `Manifest` | 插件的自描述规格书。全库统称 `manifest.toml`。 | `plugins/<plugin>/manifest.toml` | 纯声明式静态元数据，**全字段可选，无文件 = 全默认**。 |

「源（Source）」概念已随 R0-2 删除——git URL 即源（S1 落地时兑现），引擎不设供给方抽象。

### 严正排除项
* **系统软件包（pacman / AUR / Flatpak 包）**：不是插件！它们只是插件声明书里写的 `dependencies`。
* **仅声明单元（declaration-only，greeter 形态）**：是插件！`greeter` 这类
  「只声明副作用、无生活区」的可选单元（optional + packages + hooks + [privilege]，
  磁盘上只有 manifest 与 hooks/）；`on` = 装包 + hooks + 落状态，`off` = 纯落状态，
  doctor 恒 `Synced`。R0-2 的 packages-only 供给面（`deploy = false` × 18 个推荐软件
  插件 + `deps apps` 菜单）已随 R0-2 步 5 处决：插件装包统一走 `laxland on <plugin>`
  部署单路径；退役键 `deploy` / `detect` 在 manifest 解析层即报错（历史退役台账见 §7）。

### 引擎分层契约（依赖方向冻结）

P4 架构下，引擎收敛至 `deploy/`、`state/`、`system/`、`tui/` 四大清晰领域（过度工程的 `kernel/` 目录彻底解散）：**engine 是执行流编排，其余模块互不认识**。

```
engine（部署执行流：原子置换、快照收存与安全网）
 ├─► catalog   唯一扫描插件蓝图与 manifest 的模块，内置拓扑依赖排序（Kahn 纯函数）；
 │             蓝图根：`plugins/` → 裸 ID
 └─► store     唯一读写 state.json 的模块（纯净状态域，纯标库 json）
```

* 禁止绕过 store 直写 state.json，禁止绕过 catalog 直读蓝图；
* `catalog` 保持纯粹，内置轻量拓扑排序（无外部依赖）；
* deploy.atomic、Vault、事件通知、插件生命周期钩子（`post_install` / `post_remove`，
  执行插件目录内 `hooks/<名字>` 脚本，注入 `PYTHONDONTWRITEBYTECODE=1`）只允许 engine 触碰；
* doctor 三态状态校验（`audit_plugins`：`Synced` / `Drifted` / `Ghost`）是只读能力，
  收敛在 engine（受管文件元数据知识只此一家）。

---

## 3. 正交模型与状态机 (Orthogonal State Machine)

插件与形态各管各的，两轴严格垂直正交（形态由 `use` 动词承载，R0-2 杀词并轨）：
* **开关状态（横轴，存在性）**：用不用该软件？（`enabled` ↔ `disabled`）
* **外观形态（纵轴，呈现参数）**：软件长什么样？（整型形态 + 槽位轴，见 [forms](forms.md)）

```
                [ Disabled ] (停用态：实机无文件，自定义配置收存)
                     │
           on / enable       off / disable
         (预检清单与安装)   (归档抹净还原白纸)
                     ▼
                [ Enabled ]  (启用态：实机存在配置，服务活跃)
                     │
                     └── 内部形态切换：use（不改变 Enabled 状态）
```

### 插件状态机规则
1. **启用动作 (`on` / `enable`)**：
   - 依赖解析器遍历依赖链：若下游依赖未启用，一同列入启用预检清单；
   - 检查外部包：若缺少 pacman/AUR/APT/DNF 包，调用 `laxland.system.pkg` 提示安装；
   - 从 `vault/<plugin>/` 捞回自定义文件与最新蓝图合并（捞回即消费：归档移入实机后
     Vault 清空，用户已删除的自定义不会被下次启用复活）；
   - 原子置换进 `~/.config/<target>` 并完成模板渲染；
   - 状态经 store 写入 `state.json`，随后发出一次 `plugin-changed` 事件（见 §6，尽力而为，无订阅者即 no-op）；
2. **停用动作 (`off` / `disable`)**：
   - 反向依赖检查：若有其他已启用插件依赖它且未带 `--cascade`，强行阻断并报警；
   - 将 `~/.config/<target>` 中的 `__custom__` 与 `preserve` 文件原子移入 `vault/<plugin>/`；
   - 彻底删除受管文件，空目录删除，实机恢复纯白；非受管的外来文件不吞——
     幸存并在报告中列明（doctor 记 `Ghost`），绝不背地里吃掉用户文件；
   - 状态经 store 写入 `state.json`；
   - 真诚报告交底：明确告知配置已归档，二进制包保留在系统（不背着用户 sudo 卸包）；
   - 发出同一 `plugin-changed` 事件（见 §6，无订阅者即 no-op）。

### 状态记录形状（KM0 冻结）

`state.json` 中每条插件记录只含五个字段。状态校验与 doctor 全部建立在其上，实现不得私加：

| 字段 | 类型 | 含义 |
|---|---|---|
| `state` | `enabled` / `disabled` | 开关轴唯一状态 |
| `form` | `string` | 整型形态轴当前选择（R0-2 由 `preset` 改名迁移） |
| `files` | `map<相对路径, sha256>` | 受管文件哈希快照，`Drifted` 判定依据 |
| `vault` | `路径?` | 停用时自定义文件的归档位置；有归档物才落路径（R0-2 修订：`use`-only 记录为 null） |
| `updated` | `ISO 时间戳` | 最近一次状态更新时间 |

插件记录统一挂在 `state.json` 顶层的 `plugins` 键下，以插件 ID 为键；`updated` 为带时区的
ISO 8601 时间戳。插件记录的读写只经 `laxland.state.store`，任何模块不得绕过。

`files` 快照口径（KM2 落地，KM3 扩展，#139 收敛）：只记**引擎铺设的模板产物**——
`__custom__` 与 manifest `preserve` 文件属用户心血，不入快照、不参与 `Drifted` 判定；
`preserve_values` 目标文件计入；symlink 记 `link:<目标>`；`post_install` 钩子在快照**之前**
运行，钩子落进插件自身生活区的产物自动入快照、`off` 走正常抹白（钩子落生活区外的产物由
`post_remove` 自清，见 [manifest-schema](../reference/manifest-schema.md) 钩子契约）。

**carry 不变式（#139）**：部署时按基线判定搬入的用户文件（改动文件与自放文件）**永不入受管记录**
——若计入受管，下次部署会把它当作"引擎铺设过且未被动过"的文件用新模板覆盖，导致自吞用户数据。
推论：所有权只经 `on`（收编）增长，`update` 永不把新路径登记为受管。`update`/install 在
部署 + 钩子重放之后经 `resnapshot_plugins` 重登记受启用插件（搬入文件剔除），使受管快照始终
等于"引擎上次铺设的内容"；`on` 的快照同样剔除搬入文件。doctor 状态校验按受管条目逐文件
比对（缺文件、内容漂移各自成立），搬入的用户文件不构成 Drifted 噪音。
领地按受管基线划：基线里有、用户没动过、这次 payload 不再含的路径（钩子产物）随 swap
退场、由钩子重放重铺、resnapshot 重新登记——KM3「产物受管、off 抹白」在 carry 下
依然成立，且不进搬运报告。`__pycache__`/`*.pyc` 两侧 walk 剪除，永不搬入或报告。

停用时无受管快照（`files` 空：从未经状态开关，或停用后再现内容）的插件按**蓝图具名**
撤回——引擎 payload 文件回收，其余内容原地幸存并报 `foreign-left`（#139：v3 时代
未登记的实机目录不得被 `off` 整域吞掉）；单文件插件（`target=`）无 Vault 进出，
其唯一实机文件若不在受管快照内同样幸存并上报。

**merge 插件（KM3.5，共享生活区）**：manifest 声明 `morphology = "merge"` + `~/` 前缀
或 `xdg:<KIND>/…` 的 `target`（如壁纸落 `xdg:PICTURES/Wallpapers`，解析为
XDG 图片目录下的 `Wallpapers`，与 Noctalia、壁纸选择器、doctor 同源）
即声明「生活区是共享空间」——
`on` 走 no-clobber 增量合流（已存在的文件永不覆盖、永不删除），快照只记部署实际
落下的文件；`off` 只撤回快照文件，pack、用户自有壁纸等外来内容原地幸存并在报告
列明（`foreign-left`），目录本身只在清空后消失；doctor 对停用 merge 插件的
Ghost 判据 = 蓝图具名文件残留，共享目录因外来内容存在不构成 Ghost。merge 插件
同样无 Vault 进出、不支持形态轴。

---

## 4. Manifest Schema v2 极简规范

坚持**约定优于配置（Zero-Config by Default）**：
* 插件名称 = 目录名；
* 部署目标 = `~/.config/<目录名>`（除非显式指定 `target`）；
* 系统包名 = `[<目录名>]`（除非显式指定 `packages`）；
* **无 `manifest.toml` = 100% 采用全默认**（如 `kitty/` 目录不需要任何 TOML 文件）。

### 差异化字段范式（只写例外）

```toml
# 目标路径例外（如单文件目标）
target = "starship.toml"

# 系统包名例外（如带连字符或特殊命名）
packages = ["mission-center"]
packages_aur = ["brave-bin"]
packages_flatpak = ["com.qq.QQ"]

# 依赖的其他 LaxLand 插件
dependencies = []

# 跨部署保留文件与可执行脚本权限
preserve = ["monitor.kdl"]
chmod = ["scripts/*.sh"]

# 形态轴（整型轴旋钮 + 槽位轴声明，R0-2 并轨单节）
[forms]
reload = ["niri", "msg", "action", "load-config-file"]

[forms.effects]
target = "effects_normal.kdl"
source_dir = "effects"
default = "default"

# 特权声明（涉及 /etc 修改）
[privilege]
requires_root = false
system_paths = []
```

### 声明边界

manifest 只声明上述字段，不追求覆盖一切。插件的外部副作用走**插件本地钩子**：
`post_install` / `post_remove` 指向 `plugins/<plugin>/hooks/<名字>` 可执行脚本，
由 transaction 执行（KM3 契约，`<module>:<function>` 旧形态已随 `modules/`
退役；详见 [manifest-schema](../reference/manifest-schema.md) 钩子契约）。systemd 服务启停等
跨系统声明字段仍暂不进 manifest：属插件内部行为，出现真实需求再议（登记于
[delayed-decisions](delayed-decisions.md)）。完整字段参考（含 `label` / `category` / `optional` / `preserve_values` 等展示与包元数据字段）见 [manifest-schema](../reference/manifest-schema.md)。

---

## 5. 生命周期动词（终态八条）

命令行动词终态八条：`list` / `on` / `off` / `use` / `add` / `remove` / `update` / `doctor`。
`on` / `off` 另有语义等价长动词（`enable` / `disable`）。不设更短的缩写别名——动词
已经够短，别名只是要供养的表面：

```bash
# 1. 查看全景清单或单个详情
laxland list [plugin]

# 2. 开启插件（支持指定形态）
laxland on <plugin> [--form <f>]       # 等价: enable

# 3. 关闭插件（默认拒绝级联，显式 --cascade 才级联关闭下游依赖）
laxland off <plugin> [--cascade]       # 等价: disable

# 4. 形态轴切换（整型轴 + 槽位轴，机制见 forms.md）
laxland use <plugin> [list|<name>|save <name>|...]

# 5. 安装第三方插件（独立仓 git URL、合集仓 #subpath/--path、本地目录或已缓存仓库 <repo>/<plugin>）
laxland add <git-url[#subpath]|local-dir|repo/plugin> [--path <subpath>] [--ref <branch>] [--enable]

# 6. 移除第三方插件（停用 → 按所有权账本撤回 → 非管辖区时间戳备份）
laxland remove <plugin>

# 7. 更新第三方插件（diff 预览、拒绝非 fast-forward、校验失败自动回退；支持 --check / --all）
laxland update <plugin>                # 无参 update = 引擎自更新（参数分派，撞名裁决 S1-0）

# 8. 对账检查（实机文件 vs 账本三态审计）
laxland doctor [plugin]

# 9. 插件仓库管理（分组动词：list / add / edit / remove / enable / disable / refresh / browse）
laxland repo <subcommand> ...
```

安装语义（S1 契约）：`add` 绝不执行包内代码、无 install hook、无 sudo——clone 到
staging、校验（与加载同一套检查）、id 冲突检查、落位第三方根
`~/.local/share/laxland/plugins/<id>/`、来源记账（账本顶层 `sources` 键），默认
off（`--enable` 顺带启用）。`remove` 撤回只认所有权记录；非管辖区（用户自有、
来源不明）内容时间戳备份，绝不抹白。第三方落位、id 规则（简洁裸名或 reverse-DNS）与禁软链词表见
[manifest-schema](../reference/manifest-schema.md) 第三方章。

仓库订阅语义：插件仓库配置保存在账本顶层 `repos` 键（与记录已装插件来源的 `sources`
键相互独立），镜像缓存位于 `~/.local/share/laxland/repos/<slug>/`（避开 standalone
模式下 `env.cache_dir == env.repo_dir` 的冲突），采用 `flock` 并发锁与 5 分钟 TTL 戳；
仓库刷新只更新镜像缓存，不触碰已装插件，移除仓库也不删除已装插件。内置仓库预设默认禁用、
不自动拉取、可禁用、可编辑、可删除；删除后记 `official_repo_removed = true` 防复活，
可经 `laxland repo add official` 或 UI 按钮恢复。

---

## 6. 运行态插件与事件端口（Runtime Plugins & Event Seam）

引擎核心不绑定具体桌面外壳实现，只冻结以下三条运行态插件与事件契约：

1. **点分命名空间保留**：`shell.` 与 `laxland.` 前缀由官方保留（`laxland/deploy/catalog.py`、`laxland/deploy/sources.py` 与 `laxland/deploy/repos.py` 均拦截第三方插件注册该前缀）。状态键统一使用插件 `id`，引擎执行流不按前缀特判具体外壳。
2. **运行态判定（`kinds` 不含 `config`）**：manifest 的 `kinds` 不含 `config` 时推导为 `morphology = "runtime"`——无载荷部署、无 `~/.config` 生活区、无 Vault 进出、不支持形态轴；`on` / `off` 仅更新 `state.json` 并派发一次事件，不触碰实机目录，doctor 恒 `Synced`，且包供给扫描（`discover_manifest_apps`）将其排除。
3. **通用 `plugin-changed` 事件端口**：`laxland/deploy/engine.py` 提供 `set_event_sink(sink)` 抽象端口，插件状态落账后尽力触发一次 `plugin-changed(plugin_id, state)`。外部宿主按需注入投递器；无订阅者时为 no-op，回调异常仅记录 WARN 而不阻断插件事务。

---

## 7. 深层防御与历史退役清单

1. **包管理非对称**：`off` / `disable` 只撤回配置与桌面集成，绝不私自调用 `sudo` 卸载系统包，以避免打断和破坏系统依赖；保留的系统包在执行报告中如实列明。
2. **单文件特例一律铲除**：全库 `plugins/` 顶层 100% 目录平铺化（单文件目标通过目录内 `manifest.toml` 的 `target` 字段表达，如 `plugins/starship/`），不保留 sidecar 机制。
3. **Vault 纯文件平铺**：`~/.local/state/laxland/vault/<plugin>/` 保持目录镜像平铺，不建数据库，不打包压缩，用户肉眼直观可见。
4. **已执法退役清单（已归档）**：KM1–KM5 与 R0-1–R0-3 阶段登记的全部过渡机制与退役对象均已完成物理清理，并由 `tests/test_ai_specs.py` 的物理缺席断言持续守卫；完整历史退役表已归档至 [archive/roadmap-history.md](../archive/roadmap-history.md)。
---

## 8. 路径与环境术语表（原 concept-glossary，KM3.5 并入）

路径在 `laxland/system/env.py` 的 `Environment` 定义（`configs_src` → `units_src` → `plugins_src`，两级正名）：

| 术语 | 定义 | 实际路径 |
|---|---|---|
| `repo_dir` | 源码所在地（cache / clone / system 三选一，谁被跑谁赢） | `~/.cache/laxland` / clone 路径 / `/usr/share/laxland` |
| `config_dir` | 部署目标，恒定 | `~/.config` |
| `nyx_dir` | LaxLand 自己的家：backups / 用户形态 / hooks | `~/.config/laxland` |
| `state_dir` | 运行时状态存储（`state.json`）与瞬态（lock + log） | `~/.local/state/laxland`（XDG_STATE_HOME） |
| `data_dir` | 第三方插件物理落位根（数据域，H4；复制不软链，H8） | `~/.local/share/laxland`（XDG_DATA_HOME）；插件住 `data_dir/plugins/<id>/` |
| `plugins_src` | 仓库插件蓝图源（原 `configs_src`） | `repo_dir/plugins` |
| `forms_dir` | 用户私有形态存储 | `nyx_dir/forms` |
| `hooks_dir` | 用户自定义部署后置钩子脚本 | `nyx_dir/hooks` |

边界规则：LaxLand 元数据**只许在 `~/.config/laxland/`**，不许往 `~/.config/<plugin>/`
里塞 LaxLand 自己的东西（`__custom__` 是约定保留名，属插件配置的一部分；`manifest.toml`
是仓库元数据，部署时被跳过）。`~/.config/laxland/` 放用户数据（backups、forms）；
`~/.local/state/laxland/` 放运行时账本与瞬态（lock、log）。第三方插件是数据不是配置
（H4），住 `data_dir/plugins/`；来源（url / commit / added）记账本顶层 `sources`
键——账本仍是唯一真相，不在插件目录里藏 sidecar。不混用。
