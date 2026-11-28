---
name: cookbook-audit
description: 按照 SICAU-PMT Cookbook 质量标准对 Jupyter Notebook 进行结构化审计与评分。当需要评审、打分或改进任意 Cookbook Notebook 时使用。
---

# Cookbook Audit

## 使用说明

依据同目录下的 [`style_guide.md`](style_guide.md) 与评分量表，对指定的 Cookbook Notebook 进行全面审计，输出 20 分制评分与可执行的改进建议。

> **重要**：开始审计前请先阅读 `style_guide.md`，了解标准模板与正反示例。

## 审计流程

1. **阅读风格指南**：查阅 `style_guide.md` 掌握规范与模板。
2. **确认目标 Notebook**：若未提供路径，先向用户确认。
3. **运行自动化预检**：
   ```bash
   uv run python .agent/skills/cookbook-audit/validate_notebook.py <notebook.ipynb>
   ```
   - 脚本会自动检测硬编码密钥、引言结构、pip 安装输出抑制、代码说明完整性、冗余调试输出、变量命名、`MODEL` 常量与总结段落。
   - 同时会在 `.agent/skills/cookbook-audit/tmp/` 下生成无输出的 Markdown 审阅稿（该目录已被 `.gitignore` 忽略），便于高效通读。
4. **人工精读与打分**：结合 Markdown 审阅稿与原始输出，从 4 个维度（每项 5 分，共 20 分）客观打分。
5. **输出结构化报告**：按下方报告模板呈现，并给出具体片段修改建议。

## 审计报告模板

```markdown
### 执行摘要
- **总分**: X/20
- **核心亮点**（2～3 条）
- **关键问题**（2～3 条）

### 分项评分
1. **叙事质量（Narrative Quality）**: X/5 — [简要依据与示例]
2. **代码质量（Code Quality）**: X/5 — [简要依据与示例]
3. **技术准确性（Technical Accuracy）**: X/5 — [简要依据与示例]
4. **可操作性与理解度（Actionability & Understanding）**: X/5 — [简要依据与示例]

### 优先级改进建议
1. [P0/必须修复] ...
2. [P1/重要改进] ...
3. [P2/可选优化] ...

### 具体修改示例
[引用 Notebook 中的具体片段并给出改写建议]
```

## 快速检查清单

**引言（Section 1）**
- [ ] 以真实问题或价值切入（1～2 句），而非堆砌工具名词
- [ ] 解释为什么重要（1～2 句）
- [ ] 列出 2～4 条具体、可衡量的学习目标（TLOs/ELOs）

**前置条件与环境准备（Section 2）**
- [ ] 明确列出所需知识与软件/API 环境
- [ ] 使用 `%%capture` 或 `%pip install -q` 抑制冗长的安装输出
- [ ] 相关依赖合并在一条安装命令中
- [ ] 使用 `dotenv.load_dotenv()` 读取密钥，严禁硬编码
- [ ] 顶部定义 `MODEL`（及可选 `BASE_URL`）常量，保持模型中立、易于切换

**正文结构与代码呈现（Section 3）**
- [ ] 逻辑递进清晰，通过示例演示而非纯文档堆砌
- [ ] 代码块前有“即将做什么”的说明，关键代码块后有“结果说明/学到了什么”的总结
- [ ] 注释解释“为什么（why）”而非复述“做了什么（what）”
- [ ] 保留干净、按序执行的预期输出，无 `error` 输出和空 Cell

**总结与延伸（Section 4）**
- [ ] 回扣引言中的学习目标
- [ ] 给出迁移到实际项目的建议或下一步延伸方向

**技术与元数据要求**
- [ ] 除配置 API Key 外，可从头顺序执行无需修改代码
- [ ] 已在 `authors.yaml` 与 `registry.yaml` 正确登记并通过 `make check`

## 内容理念：Action + Understanding

- **问题优先**：从读者正在面对的工程或科研痛点出发。
- **可迁移知识**：不只给“能跑的代码”，更讲清背后原理、适用边界与局限性。
- **模型中立**：鼓励使用标准 OpenAI 兼容接口或清晰的抽象层，方便读者按需切换不同模型（如本地开源模型、DeepSeek、Qwen、Gemini、OpenAI、Anthropic 等）。
- **学习契约**：开头约定学习目标，结尾逐一呼应。
