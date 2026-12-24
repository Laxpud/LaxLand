---
name: fork-and-trim
description: >-
  Selectively port compositor or desktop plugin recipes from mature upstream
  references into LaxLand plugins/ without full upstream merges.
---

# Fork & Trim（定向抽抄与减法适配）

凡有成熟上游配方，优先按插件目录物理拷入再做减法适配，严禁全库硬合或从零脑补。

## 步骤

1. **只读比对基线**：临时浅克隆目标参考仓库或核对上游配方差异，不直接合并上游引擎文件。
2. **定向拷入插件目录**：仅复制目标插件目录到 `plugins/<name>/`，保留核心防护与清理钩子。
3. **适配 LaxLand 契约**：
   - 统一路径到 `~/.config/laxland`、`~/.local/state/laxland` 与 `/home/user` 占位符；
   - 对齐三 WM 键位矩阵、`shell-action.sh` 网关与硬件中立 `input` / `__custom__` 边界；
   - 补齐 `manifest.toml` 中的 `[platforms.ubuntu]` / `[platforms.fedora]` 显式声明。
4. **验证收口**：运行 `python3 -m tests.check` 与对应定向单测，确认零软链接与零残留撤回。
