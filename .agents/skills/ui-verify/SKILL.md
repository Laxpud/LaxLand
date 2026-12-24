---
name: ui-verify
description: >-
  Run automated visual and runtime self-verification after modifying the
  LaxLand Textual TUI (laxland/tui/). Use before handing UI changes back to the
  user for final visual review.
---

# UI Verify（TUI 视觉与运行态自审）

修改 `laxland/tui/` 后，先自审再交付人工过目。

## 步骤

1. **定向单测与契约门禁**：
   - 运行 `python3 -m unittest discover -s tests/tui -q`（含 Textual Pilot 交互与多尺寸无头渲染路径）；
   - 若涉及文案或命令入口，补跑 `python3 -m unittest tests/test_i18n.py tests/test_ai_specs.py`。
2. **布局与风格检查**：
   - 对照 `llms-wiki/tui-design-system.md` 确认 `80×24`、`104×34`、`160×45`、`56×30` 视口无横向溢出、无长横条、无未译原始键、无硬编码 hex。
3. **修净交付**：发现问题就地修复并重跑步骤 1；交付时注明验证命令与仍需实机终端过目的项。
