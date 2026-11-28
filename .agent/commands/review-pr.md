---
description: 标准化审阅 Pull Request 并生成结构化反馈
---

对指定的 Pull Request（编号或 URL）执行代码与 Notebook 审阅。

## 执行步骤

1. 获取 PR 上下文：
   ```bash
   gh pr view <PR_NUMBER>
   gh pr diff <PR_NUMBER>
   ```
2. 按照 `.agent/agents/code-reviewer.md` 的清单审查所有变更：
   - 若包含 `.ipynb`，结合 `.agent/skills/cookbook-audit/SKILL.md` 审查结构、密钥与教学质量
   - 若包含 `authors.yaml` / `registry.yaml`，检查排序、Schema、路径与分类合法性
   - 若包含 `web/` 改动，关注交互逻辑、浅色/深色主题与移动端响应式表现
3. 按以下格式呈现审阅报告：

```markdown
## PR Review

**Recommendation**: APPROVE | REQUEST_CHANGES | COMMENT

### Summary
[1～2 句概述本 PR 的核心改动]

### Actionable Feedback (N items)
- [ ] `path/to/file.py:42` - 具体问题描述与修复建议
- [ ] `notebooks/topic/guide.ipynb`（位于 `MODEL = ...` 所在 Cell）- 具体建议

### Detailed Review
- **Code Quality**: ...
- **Security**: ...
- **Suggestions**: ...
- **Positive Notes**: ...
```

4. 在向 GitHub 发布评审前先与维护者确认动作（`--approve` / `--request-changes` / `--comment`）。
