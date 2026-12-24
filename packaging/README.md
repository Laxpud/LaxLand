# packaging — Arch 打包配方与维护说明

本目录维护 `laxland-git` 的 Arch Linux 本地打包配方：包含引擎（`laxland/`）、全部 19 个插件蓝图（`plugins/`）与 `CHANGELOG.md`。`.system-install` 标记驱动系统包模式（更新交由 `pacman`，引擎不越权执行 `git pull`）。

## 文件说明

| 文件 | 职责 |
| --- | --- |
| `PKGBUILD` | 包配方。`depends` 仅包含引擎运行时（`python`）；各插件依赖全部归入 `optdepends`，启用插件时由 `laxland on <plugin>` 披露并代装 |
| `gen-deps.py` | 依赖数组自动汇聚工具：增删插件依赖只改 `plugins/*/manifest.toml`，运行 `python3 packaging/gen-deps.py --update` 重写生成块 |
| `laxland-git.install` | `libalpm` 提示钩子：升级只替换 `/usr/share/laxland` 蓝图，永不自动覆写用户 `~/.config/` |

## 本地构建与复验

```bash
cd packaging
makepkg -si
HOME=$(mktemp -d) /usr/bin/laxland test
```

使用 devtools 构建并做静态检查：

```bash
cd packaging && extra-x86_64-build
namcap laxland-git-*.pkg.tar.zst
```

## `namcap` 已知假阳性（勿盲目“修复”）

| 报错 | 定性 |
| --- | --- |
| `glib2 detected and not included` | `gi.repository` 经 `python-gobject` 传递（`noctalia` 插件声明链已覆盖）；`namcap` 不解析传递依赖 |
| `python-typing_extensions detected` | 仅限类型注解分支，运行时不触达（引擎要求 Python 3.11+） |
| `Dependency bash detected and implicitly satisfied` | `bash` 由 `base` 元包保证 |
