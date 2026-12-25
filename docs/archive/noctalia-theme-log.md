# Noctalia 主题适配与排障历史记录（冻结）

> 冻结日期：2026-12-24。原为 `plugins/noctalia/README.md` 中的 GTK Material You 移植笔记、关键决策说明与历史问题排查全记录（Problem 1–12），现按文档宪章归档冻结；现行目录说明与主题同步机制见 [plugins/noctalia/README.md](../../plugins/noctalia/README.md)。
> 注：文中出现的 `theme-sync.sh` 引用为 P4 清算前的历史记录，现行系统写手已统一收归 `laxland/system/theme.py`（`laxland theme sync`）。

---

## 1. GTK4 `@media` 双块设计与 `settings.ini` 保留决策

### GTK4 `@media` 双块机制

`gtk-4.0.css` 原本用无条件 `@define-color` 写死颜色（如 `@define-color window_bg_color #131318;`）。libadwaita 的 `AdwStyleManager` 读 portal `color-scheme` 切深浅，其自身的 `libadwaita.css` 用 `@media (prefers-color-scheme)` 包裹颜色定义（159 个 `@media` 块）。无条件 `@define-color` 优先级高于 `@media`，导致切换 light 后 Nautilus 背景仍卡在 dark。

最初怀疑 `gtk-4.0/settings.ini` 的 `gtk-application-prefer-dark-theme` 干扰了 libadwaita，但实机验证推翻了该假设：
1. 删掉该 key 后 Nautilus 仍不跟随（视觉卡 dark）；
2. 真正起作用的是将 `gtk-4.0.css` 改为双 `@media (prefers-color-scheme: dark/light)` 块；
3. 该 key 仅产生一条 cosmetic `Adwaita-WARNING`，不影响 libadwaita 功能；
4. Brave（Chromium 114+）启动时通过 `GtkSettings` 读取该 key 作为冷启动暗色兜底，因此不能删除。

最终方案：把 M3 `@define-color` 与 widget 规则分别包入 `@media (prefers-color-scheme: dark)` 与 `@media (prefers-color-scheme: light)` 块，使用 Noctalia 模板引擎的 `.dark.` / `.light.` 模式取色（见 [05_THEMING_PALETTES_AND_TEMPLATES.md](../upstream/noctalia/05_THEMING_PALETTES_AND_TEMPLATES.md)），模式无关部分（语义色、GTK3 legacy 命名色、水果参照色、固定 shade/shadow）留在 `@media` 外。

---

## 2. GTK Material You 模板移植笔记（HyprYou SCSS → Noctalia 模板）

`plugins/theme/gtk-3.0.css` 与 `plugins/theme/gtk-4.0.css` 移植自 [HyprYou](https://github.com/hyprland-material-you) 的 `gtk3.scss` / `gtk4.scss`，不引入 dart-sass 依赖，直接展平为纯 CSS + Noctalia Jinja2 模板。

### 转换规则与零过滤器策略

| SCSS 写法 | Noctalia 模板写法 | 说明 |
| --- | --- | --- |
| `$primary` / `#{"" + $onSurface}` | `{{ colors.primary.default.hex }}` | 变量 → M3 token |
| `color.mix($X, transparent, 38%)` | `rgba({{ colors.x.default.rgb_csv }}, 0.38)` | 与透明色混合 = 设 alpha，用 `rgb_csv` 零过滤器输出 |
| `color.mix(transparent, $X, 92%)` | `rgba({{ colors.x.default.rgb_csv }}, 0.08)` | 反向，alpha = 1 − N% |
| `color.mix($A, $B, 90%)` | `color-mix(in srgb, A 90%, B)` + flat token 上行回退 | GTK4 4.10+ 覆盖，GTK3 自动跳过取上行 flat token |
| `&:hover { ... }` | `selector:hover { ... }` | 嵌套展平 |
| `@use` / `@at-root` / `// <post:...>` | 删除 | SCSS 专用指令 |

### 移植裁决与已知陷阱

- **保留**：语义水果色（`STRAWBERRY` / `BANANA` / `BLUEBERRY` 等）、libadwaita M3 映射块（`accent_bg_color` / `window_bg_color` 等）、GTK3 legacy 命名色（`theme_bg_color` 等）。
- **删除**：HyprYou 专有 `window.hypryou-dialog`、Budgie 命名色；修正原 SCSS 拼写错误 `through` → `trough`。
- **`foreground` token 不可用**：Noctalia 模板引擎不暴露 `foreground`，`window_fg_color` 必须用 `on_background` 替代。
- **`gtk-dark.css` 软链接陷阱**：若 `~/.config/gtk-{3,4}.0/gtk-dark.css` 存在指向 adw-gtk3 的软链接（`@import url('libadwaita.css')`），其后加载会覆盖 `gtk.css` 的 M3 配色。
- **Qt 自动跟随**：会话环境设置 `QT_QPA_PLATFORMTHEME="gtk3"` 时，Qt 应用可直接跟随 GTK M3 配色（与 Kvantum 路径独立）。

---

## 3. 问题与解决全记录（Problem 1–12）

### Problem 1: `laxland theme toggle` 不广播 gsettings

- **症状**：toggle 后 Chrome/Edge/Brave/Kitty 深浅色不跟随。
- **根因**：`toggle` 分支调用 `noctalia msg theme-mode-toggle` 后直接 `exit 0`，跳过 `set_system_theme`、INI 同步、kitty reload。
- **修复**：toggle 后 `sleep 0.3` → 读回新 mode → 继续跑完整 sync 流程。
- **状态**：已解决。

### Problem 2: 旧 `theme-sync.sh` step 8 有害（config-reload + templates-apply）

- **症状**：`gtk.css` 渲染错色（切 light 时仍为 dark 配色）+ 调色板更新延迟翻倍。
- **根因**：hook 在 Noctalia 调色板重算之前触发，`templates-apply` 用旧调色板渲染；且 `config-reload` 会把 Noctalia 调色板更新从 ~6s 拖慢到 12–20s。
- **修复**：移除 step 8。Noctalia 调色板更新后会自动渲染 user templates（实测 ~6s），无需在 hook 中重复触发。
- **状态**：已解决。

### Problem 3: GTK Material You 模板未部署

- **症状**：`templates-apply` 不碰 `gtk.css`。
- **根因**：工作树的 `noctalia-config.toml` GTK 注册块与模板从未部署到实机；注册后 `templates-apply` 0.023s 重渲染正常，无占位符残留。
- **状态**：已解决。

### Problem 4: `atomic_update_ini` 未转义 regex 特殊字符

- **症状**：key 含 `.`、`[` 等正则特殊字符时匹配失败。
- **修复**：先转义正则特殊字符再匹配（现已收归 Python 实现）。
- **状态**：已解决。

### Problem 5: Nautilus（GTK4/libadwaita）深浅模式不跟随

- **症状**：切换 dark↔light 后，Nautilus 窗口一直保持 dark，重启才跟。
- **真根因**：`gtk-4.0.css` 用无条件 `@define-color` 写死 dark 颜色，覆盖了 libadwaita 自身的 `@media (prefers-color-scheme)` 块。
- **修复**：重构 `gtk-4.0.css` 为双 `@media (dark/light)` 块（同时保留 `settings.ini` 的 `prefer-dark-theme` 喂 Brave）。
- **状态**：已解决。

### Problem 6: Brave（Chromium）深浅模式不跟随

- **症状**：删除 `prefer-dark-theme` 后 Brave 不跟随深浅切换；恢复后仅启动时跟随，toggle 时不实时变色。
- **根因**：`GtkSettings` 只在启动时读 `settings.ini`；经反编译验证 `colorreload-gtk-module` 只监视 `~/.config/gtk-3.0/colors.css`，不读 `settings.ini`，对 Brave 无用。
- **修复**：恢复写入 `prefer-dark-theme` 解决冷启动跟随；运行期 toggle 见 Problem 11。
- **状态**：部分解决。

### Problem 7: Noctalia 调色板更新延迟 ~6 秒

- **症状**：模式切换后，`gtk.css`（M3 配色）约 6 秒后才更新。
- **根因**：Noctalia 壁纸 Material You 调色板重算固有耗时。
- **状态**：可接受（深浅模式借 portal/`@media` 秒跟，M3 颜色 ~6s 跟）。

### Problem 8: 旧 `gtk uninstall` 不持久

- **根因**：GTK 模板注册写在源 `noctalia-config.toml`，重部署会自动恢复（现已统一纳入插件开关与 `hooks/render-gtk` / `hooks/remove-gtk-css`）。
- **状态**：已随插件模型演进收口。

### Problem 9: `gtk-3.0.css` 含 GTK4 专有属性 `transform`

- **症状**：Brave 报 `Theme parsing error: 'transform' is not a valid property`。
- **修复**：删除 `gtk-3.0.css` 中 `scale.marks-after slider` 的 `transform: none`；`gtk-4.0.css` 保留。
- **状态**：已解决。

### Problem 10: 重启后 Nautilus 延迟显示 M3 主题

- **症状**：冷启动后 Nautilus 初期显示 libadwaita 默认外观，等待 Noctalia 渲染完成后仍需一次 toggle 或重启才能加载新 `gtk.css`（GTK4 不热重载 CSS 文件）。
- **状态**：已知 GTK4 上游特性限制。

### Problem 11: Brave（Chromium）toggle 时不实时变色

- **症状**：`laxland theme toggle` 后 Nautilus 秒跟，但 Brave 不变色，需重启。
- **根因**：Brave 在非 GNOME Wayland 合成器（如 Niri）冷启动时，XDG Desktop Portal `SettingChanged` 信号订阅未正确初始化（实测直接 `gsettings set org.gnome.desktop.interface color-scheme` 亦不响应）。
- **唤醒方法**：在 `brave://settings/appearance` 手动切换一次外观模式（如「经典」→「GTK」→「经典」），重新激活 `NativeTheme` 观察者后即可实时跟随。
- **已证伪方案**：
  - 延迟重广播（`sleep 0.5; gsettings set ...`）：dconf 对同值写入去重不发信号，且分离子壳逃逸 `flock` 会在快速 toggle 时引发回退竞态（PR #26 该 hunk 实测证伪未合入）。
  - CDP 自动导航：`brave://` 禁止 CDP 导航。
- **状态**：确认为 Brave 上游冷启动 bug，保留手动唤醒指引。

### Problem 12: GTK4 标题栏最小化/最大化/关闭按钮显示成同心圆

- **症状**：Nautilus、GTK Demo 等 GTK4 应用标题栏右侧三个按钮显示成外圆套内圆的同心圆。
- **真根因**：`GtkButton` 子部件为图标时自动附带 `.image-button`；用户 CSS（`USER=800`）压过 libadwaita（`THEME`），我们的 `.image-button` 规则画了外圆，libadwaita 的 `windowcontrols > button > image` 又画了内圆。
- **修复**：在 `gtk-4.0.css` `@media` 块外增加 `windowcontrols > button > image { background: none; border-radius: 0; }`，清除内圆、保留 M3 大圆风格；仅改 GTK4，不动 GTK3。
- **状态**：已解决。

---

## 4. 早期排查错误假设实机证伪表

以下为早期本地排查笔记中的结论与实机核验结果对照：

| 早期假设 | 实机真相 |
| --- | --- |
| 模板已注册部署 | 当时工作树 `noctalia-config.toml` 与模板从未同步到 `~/.config/` |
| `templates-apply` 有缓存/不可靠 | 正确注册后 0.023s 重渲染正常，无缓存 bug |
| Noctalia 不自动渲染 user templates | 调色板更新后会自动渲染（~6s） |
| `config-reload` 卡 30s 网络超时 | 实测 ~0.045s，无超时 |
| `gtk-dark.css` 软链接是深浅不跟根因 | 与 GTK4 深浅切换无关（GTK4 不走 `gtk-theme-name`） |
| `.rgb_csv` 存在渲染失败风险 | 实机验证成功，0 占位符残留 |
| `palette-export --format gtk-css` 子命令可用 | 子命令不存在（`unknown command`），已被用户模板方案取代 |
| `prefer-dark-theme` 是 Nautilus 不跟的根因 | 真根因是 `gtk-4.0.css` 无条件 `@define-color` 覆盖 libadwaita `@media` |
