---
description: 基于 cookbook-audit 技能对指定 Notebook 进行全面质量审阅
---

仅审阅用户或 PR 明确指定的 Jupyter Notebook（`.ipynb`）与相关 Python 脚本。

## 执行步骤

1. 阅读 `.agent/skills/cookbook-audit/SKILL.md` 与 `.agent/skills/cookbook-audit/style_guide.md`。
2. 运行自动化预检：
   ```bash
   uv run python .agent/skills/cookbook-audit/validate_notebook.py <notebook.ipynb>
   ```
3. 审阅生成的 Markdown 审阅稿与原始 Notebook 输出，从以下 4 个维度评估：
   - 叙事质量（问题导向、学习目标、总结回扣）
   - 代码质量（清晰度、类型与错误处理、无冗余输出）
   - 技术准确性（可执行性、密钥安全、模型中立与常量配置）
   - 可操作性与理解度（可复现性、迁移价值）
4. 输出结构化审阅结论：
   - ✅ 亮点
   - ⚠️ 建议改进项
   - ❌ 必须修复的问题（附代码片段定位与修改建议）
