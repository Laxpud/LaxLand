# Noctalia 插件 (`plugins/noctalia/`)

Noctalia V5 桌面外壳集成插件，负责顶栏、通知、锁屏、壁纸联动、Material You 模板注册，以及伴生工具（Orbit 启动器、壁纸选择器）与生命周期钩子。

## 目录结构

```text
plugins/noctalia/
├── manifest.toml                  # 插件清单（Arch/Ubuntu/Fedora 依赖、chmod、hooks、forms）
├── noctalia-config.toml           # Noctalia V5 主配置（顶栏、hooks、user templates、mpvpaper）
├── zz-laxland-mpv.toml            # mpv (uosc) 动态 Material You 配色模板注册
├── zz-laxpud-bar.toml             # 默认形态显式禁用 Laxpud_bar（防 GUI 状态复生）
├── __forms__/laxpud/              # laxpud 形态覆写（启用自定义 zz-laxpud-bar.toml）
├── hooks/
│   ├── render-gtk                 # post_install：在守护进程运行时安全触发模板渲染并记收据
│   ├── remove-gtk-css             # post_remove：仅清理本插件签收的 gtk.css
│   └── gtk_css.py                 # GTK CSS 归属哈希与收据辅助模块
├── templates/
│   └── mpv-uosc-theme.conf        # mpv uosc 配色模板
├── mpv-hook.lua                   # mpvpaper 视频壁纸用 mpv 钩子
├── wallpaper-hook.sh              # 壁纸切换 hook（提取视频首帧供取色）
├── mpvpaper-sync.sh               # mpvpaper 视频壁纸同步脚本
└── tools/                         # Noctalia 伴生工具（orbit 启动器与 wallpaper_picker）
```

> 共享模板池（`gtk-3.0.css`、`gtk-4.0.css`、`niri-glow-material-you.kdl`、`palette.toml`、`mango.conf`）位于 `plugins/theme/`，由 `theme` 插件部署至 `~/.config/laxland/templates/`，脱离 `noctalia` 独立维护。模板配置中的 `/home/user` 占位符会在部署时自动替换为目标 `$HOME`。

## 注册的用户模板

`noctalia-config.toml` 与 `zz-laxland-mpv.toml` 共注册以下用户模板，壁纸或明暗切换后由 Noctalia 自动渲染（约 6 秒）：

| 模板注册名 | 渲染目标 | 用途 |
| --- | --- | --- |
| `nyxmellow_*` | `~/.local/share/fcitx5/themes/nyxmellow/` | Fcitx5 NyxMellow 动态皮肤（渲染后自动重载 `classicui`） |
| `laxland_gtk3` / `laxland_gtk4` | `~/.config/gtk-{3,4}.0/gtk.css` | GTK3 与 GTK4（双 `@media` 块）Material You 配色 |
| `laxland_niri_glow_material_you` | `~/.config/niri/colors.kdl` | Niri 动态光晕配色（独立文件，不覆写 `layout.kdl`） |
| `palette` | `~/.cache/laxland/palette.toml` | 公共 M3 色板基准（供 Orbit 与壁纸选择器读取） |
| `laxland_mango` | `~/.config/mango/noctalia.conf` | MangoWM 配色（渲染后自动 `mmsg dispatch reload_config`） |
| `laxland_mpv_uosc` | `~/.config/mpv/noctalia-theme.conf` | `mpv`（`uosc`）动态界面配色 |

## 主题同步机制

深浅模式与 Material You 配色通过三条互补路径协作：

| 信号路径 | 写入方 | 消费方与生效时机 |
| --- | --- | --- |
| Portal `color-scheme`（`gsettings`） | `laxland/system/theme.py` | GTK4/libadwaita（Nautilus）、Firefox 等实时跟随 |
| `gtk-{3,4}.0/settings.ini`（`prefer-dark-theme`） | `laxland/system/theme.py` | Brave / Chromium 冷启动暗色兜底 |
| `gsettings gtk-theme`（`adw-gtk3(-dark)`） | `laxland/system/theme.py` | 传统 GTK3 应用启动与运行期跟随 |

1. **Hook 触发与单一系统写手**：`noctalia-config.toml` 在 `[hooks]` 中注册 `theme_mode_changed = "laxland theme sync"` 与 `wallpaper_changed = ["~/.config/noctalia/wallpaper-hook.sh"]`。系统侧写入（gsettings、GTK INI、Kitty `SIGUSR1` 重载、Kvantum）统一由 `laxland/system/theme.py`（`laxland theme` CLI）承担。
2. **GTK4 实时深浅切换（双 `@media` 块）**：`plugins/theme/gtk-4.0.css` 将 M3 `@define-color` 与 widget 规则分别包入 `@media (prefers-color-scheme: dark)` 与 `@media (prefers-color-scheme: light)`；Nautilus 等 GTK4 应用收到 portal `color-scheme` 信号后即时求值切换明暗（M3 色值更新需重启应用）。
3. **部署钩子与个人 CSS 保护**：`hooks/render-gtk`（`post_install`）仅在 Noctalia 守护进程运行且目标 `gtk.css` 未被用户手改时触发 `noctalia msg config-reload && noctalia msg templates-apply` 并写入收据；停用插件时 `hooks/remove-gtk-css`（`post_remove`）仅删除本插件签收的文件。

## 常用操作

```bash
# 启用插件或切换 laxpud 形态
laxland on noctalia
laxland use noctalia laxpud

# 手动切换 / 同步系统深浅主题
laxland theme toggle
laxland theme dark
laxland theme light
laxland theme sync

# 手动重载配置并重渲染用户模板
noctalia msg config-reload && noctalia msg templates-apply
```

## 快速排障

| 症状 | 检查命令 / 处理方式 |
| --- | --- |
| Nautilus 不跟随深浅切换 | 确认渲染结果含双 `@media` 块：`grep "@media\|window_bg_color" ~/.config/gtk-4.0/gtk.css` |
| Brave 切换时不实时变色 | Brave 冷启动 portal 订阅 bug；打开 `brave://settings/appearance` 切换一次外观模式唤醒 |
| 所有应用均不跟随切换 | 检查 `gsettings get org.gnome.desktop.interface color-scheme` 与 `dconf watch /org/gnome/desktop/interface/` |
| `gtk.css` 未渲染或未更新 | 确认 `noctalia` 守护进程运行，手动执行 `noctalia msg config-reload && noctalia msg templates-apply` |
| M3 配色被默认灰覆盖 | 确认 `~/.config/gtk-{3,4}.0/gtk-dark.css` 软链接已清理 |

历史移植细节（HyprYou SCSS 转换规则、已知陷阱）与 Problem 1–12 排查全记录已冻结归档至 [Noctalia 主题适配与排障历史记录](../../docs/archive/noctalia-theme-log.md)。
