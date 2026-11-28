# SICAU-PMT Cookbook — Agent & Developer Guide

四川农业大学 **Prometheus Lab（SICAU-PMT）** 开源工程与科研实践食谱，采用基于 GitHub Pull Request 的开放投稿工作流，包含可复现的 Jupyter Notebook（`.ipynb`）、元数据索引（`authors.yaml` / `registry.yaml`）以及 Astro 静态阅读站点（`web/`）。

> 本文件面向 AI Coding Agents 与人类贡献者，定义仓库的通用约定、校验命令与工作流规范。本项目保持**模型与厂商中立**，不绑定单一模型厂商。

## Quick Start

```bash
# 安装 Python 开发与校验依赖
uv sync --dev

# 安装 pre-commit 钩子（推荐）
uv run pre-commit install

# 配置本地环境变量（切勿提交 .env）
cp .env.example .env

# 安装并预览前端站点
make web-install
make web-dev
```

## Development Commands

```bash
make format              # 使用 ruff 格式化 Python 与 .ipynb
make format-check        # 检查格式是否符合规范
make lint                # 运行 ruff lint 检查
make check               # 运行全量本地校验（格式 + lint + authors 排序 + schema + 路径 + notebook）
make fix                 # 自动修复 lint 问题并格式化
make sort-authors        # 按不区分大小写的字母顺序排列 authors.yaml
make verify-registry     # 校验 authors.yaml / registry.yaml schema、路径与外链可达性
make validate-notebooks  # 校验全部 notebook 结构、输出与基础安全规范
make test                # 运行 pytest 测试套件
make test-notebooks      # 仅运行 notebook 校验测试（支持 NOTEBOOK=path/to/nb.ipynb）
make web-build           # 构建 Astro 静态站点至 web/dist
```

或直接使用 `uv`：

```bash
uv run ruff format .
uv run ruff check .
uv run ruff check --fix .
uv run pre-commit run --all-files
```

## Code Style

- **Line length**: 100 字符
- **Quotes**: 双引号（Ruff 默认）
- **Formatter / Linter**: Ruff（同时支持 `.py` 与 `.ipynb`）
- **Python**: `>= 3.11`，优先使用现代类型注解（`str | None`、内置容器 `list[str]` / `dict[str, Any]`）

Notebooks 在 `pyproject.toml` 中放宽了 `E402`（中段 import）与 `T201`（print 输出）规则。

## Git Workflow

- **分支命名**: `<username>/<feature-description>`（例如 `alice/add-rag-cookbook`）
- **提交规范（Conventional Commits）**:
  ```text
  feat(notebooks): add hybrid search rag cookbook
  fix(web): hide featured cards during search
  docs(contributing): clarify notebook audit workflow
  ci(links): add lychee link checker workflow
  chore(deps): update ruff version
  ```
- **原子提交**: 每个提交只做一件逻辑清晰的事情。

## Key Rules

1. **API Keys 与密钥安全**:
   - 严禁提交 `.env` 或任何硬编码密钥（如 `sk-...`、`ghp_...`）。
   - 在 Notebook 中统一使用 `dotenv.load_dotenv()` 加载 `.env`，并通过 `os.environ.get("PMT_API_KEY")` 或 `os.environ.get("OPENAI_API_KEY")` 读取（支持 OpenAI 兼容接口 `OPENAI_BASE_URL`）。
2. **依赖管理**:
   - 使用 `uv add <package>` 或 `uv add --dev <package>` 管理 Python 依赖，避免手改 `pyproject.toml` 导致 `uv.lock` 不同步。
   - CI 中使用 `uv sync --frozen --dev` 保证构建可复现。
3. **模型中立与常量配置**:
   - 本仓库不绑定特定大模型厂商。Notebook 中若涉及 LLM 调用，应在顶部显式定义 `MODEL`（及可选 `BASE_URL`）常量，优先通过环境变量覆盖，例如：
     ```python
     import os
     from dotenv import load_dotenv

     load_dotenv()

     MODEL = os.environ.get("PMT_MODEL", "gpt-4o-mini")
     BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.pmtlab.cn/v1")
     ```
   - 避免在正文中散落硬编码过时或带日期快照的模型 ID；若评测/复现实验需要固定版本，请在 Markdown 中说明原因。
4. **Notebook 规范**:
   - **保留干净的顺序执行输出**：提交前重启内核并 `Run All Cells`，执行计数从 `1` 连续递增，无 `error` 输出，无空 Cell。
   - **一文一主题**：聚焦解决一个具体工程或科研问题。
   - **教学结构**：遵循问题导向的引言（含学习目标）→ 环境准备（`%%capture` 抑制 pip 冗余输出）→ 代码前后说明 → 总结与延伸阅读（详见 `.agent/skills/cookbook-audit/style_guide.md`）。
5. **质量门禁**:
   - 提交前运行 `make check`、`make test` 与 `make web-build`。
   - 切勿修改 `README.md` 除非用户明确要求。

## Agent Skills & Commands (`.agent/`)

仓库在 `.agent/` 目录下提供了可复用的 AI 审阅规范、技能与指令模板（适用于任意支持 Agent 指令的工具）：

- `.agent/agents/code-reviewer.md` — 代码与 Notebook 深度审阅清单
- `.agent/skills/cookbook-audit/SKILL.md` — 20 分制 Notebook 质量审计技能
- `.agent/skills/cookbook-audit/style_guide.md` — Notebook 写作风格指南与标准模板
- `.agent/skills/cookbook-audit/validate_notebook.py` — 自动审计与 Markdown 预览生成脚本
- `.agent/commands/add-registry.md` — 协助生成 `authors.yaml` 与 `registry.yaml` 条目
- `.agent/commands/notebook-review.md` — 审阅指定 Notebook
- `.agent/commands/link-review.md` — 审查变更文件中的外链与内链
- `.agent/commands/review-pr.md` — 标准化 PR 审阅流程
- `.agent/commands/review-issue.md` — Issue 分类与选题提案评估流程

## Project Structure

```text
authors.yaml              # 作者数据库（按不区分大小写字母序排列）
registry.yaml             # 文章索引目录（驱动网站首页与详情页生成）
notebooks/                # 投稿 Notebook 目录（按主题分目录，如 tool_use/、coding/、multimodal/、skills/）
scripts/                  # 校验与辅助脚本（validate_notebooks.py, validate_authors_sorted.py, setup_fonts.py）
tests/                    # pytest 测试套件（含 notebook 结构/安全/执行测试）
web/                      # Astro 静态网站前端（Tailwind-free 自定义设计系统 + Shiki + KaTeX）
.agent/                   # AI Agent 审阅角色、审计技能与标准指令
.github/                  # Schema、Issue/PR 模板与 GitHub Actions 工作流
```

## Adding a New Cookbook

1. 在 `notebooks/<topic>/` 下创建并从头运行验证 `.ipynb`
2. 如为新作者，在 `authors.yaml` 登记信息并运行 `make sort-authors`
3. 在 `registry.yaml` 添加文章条目（分类须符合 `.github/registry_schema.json`）
4. 运行 `make check`、`make test` 与 `make web-build`，确认通过后发起 PR
