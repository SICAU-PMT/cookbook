# 投稿指南（Contributing to SICAU-PMT Cookbook）

感谢你向 **SICAU-PMT Cookbook** 投稿！本仓库采用基于 GitHub Pull Request 的开放投稿工作流，审核可复现的 Jupyter Notebook、元数据索引与前端站点改进。

## 环境准备

### 前置依赖

- Python `>= 3.11` 与 [uv](https://docs.astral.sh/uv/) 包管理器
- Node.js `>= 20`（用于本地预览与构建 Astro 前端站点）

### 快速配置

```bash
# 1. 安装 Python 开发与校验依赖
uv sync --dev

# 2. 启用提交前自动检查钩子（推荐）
uv run pre-commit install

# 3. 配置本地环境变量（切勿将 .env 提交至 Git）
cp .env.example .env

# 4. 安装前端依赖（可选，用于预览渲染效果）
make web-install
```

## 投稿四步流程

### 第一步：编写并验证 `.ipynb`

1. 在 `notebooks/` 下选择或新建主题目录（例如 `notebooks/agents/`、`notebooks/rag/`、`notebooks/evals/`、`notebooks/tool_use/`、`notebooks/coding/`、`notebooks/multimodal/`、`notebooks/skills/`）。
2. **禁止硬编码任何密钥**：使用 `dotenv.load_dotenv()` 加载 `.env`，通过 `os.environ.get("PMT_API_KEY")` 或 `os.environ.get("OPENAI_API_KEY")` 读取（参考 `.env.example`）。
3. **保持模型中立与常量配置**：在 Notebook 顶部定义 `MODEL`（及可选 `BASE_URL`）常量，并支持环境变量覆盖，方便读者切换不同模型后端。
4. **保留干净的顺序执行结果**：在提交前重启内核并 `Run All Cells`，确保：
   - 所有代码 Cell 均有执行计数（从 `1` 开始连续递增）；
   - 保留清晰可复现的预期输出；
   - 不包含 `error` 类型输出，不残留空 Cell；
   - 安装依赖时使用 `%%capture` 或 `-q` 抑制冗长的 pip 日志。

### 第二步：在 `authors.yaml` 登记作者

在根目录 [`authors.yaml`](authors.yaml) 中以你的 **GitHub 用户名** 为键添加条目（若之前已登记可跳过）：

```yaml
your-github-username:
  name: 你的姓名或昵称
  website: https://github.com/your-github-username
  avatar: https://github.com/your-github-username.png
  affiliation: SICAU Prometheus Lab  # 可选
```

请运行 `make sort-authors` 确保 `authors.yaml` 按不区分大小写的字母顺序排列。

### 第三步：在 `registry.yaml` 注册文章

在根目录 [`registry.yaml`](registry.yaml) 中添加对应条目（也可使用前端 `/contribute/` 页面的交互式 YAML 生成器）：

```yaml
- title: 简明清晰的教程标题
  description: 用 1～2 句话说明这篇 Notebook 解决了什么问题、读者能学到什么。
  path: notebooks/agents/my_first_cookbook.ipynb
  authors:
    - your-github-username
  date: '2026-11-28'
  categories:
    - Agent Patterns
  featured: true          # 可选：申请展示在主页「推荐文章」中
  difficulty: beginner    # 可选：beginner | intermediate | advanced
  tags:                   # 可选
    - agents
    - workflow
```

允许使用的 `categories` 枚举值（定义于 `.github/registry_schema.json`）：
`Agent Patterns`、`Tools`、`RAG & Retrieval`、`Prompt Engineering`、`Evals`、`Multimodal`、`Fine-Tuning`、`Observability`、`Responses`、`Skills`、`Thinking`、`Integrations`、`Cybersecurity`、`Workflows & SDK`、`Research Notes`。

### 第四步：本地检验与发起 PR

```bash
make fix          # 使用 ruff 自动格式化 Python 与 .ipynb 代码
make check        # 校验 ruff、authors 排序、YAML Schema、路径与 Notebook 结构
make test         # 运行 pytest 自动化测试
make web-build    # 构建前端页面，验证 .ipynb Markdown / 公式 / 图表渲染
```

如需对新 Notebook 做深度教学与结构审计，可运行：

```bash
make audit-notebook NOTEBOOK=notebooks/agents/my_first_cookbook.ipynb
```

## Notebook 写作最佳实践

详细模板与正反示例请参阅 [`.agent/skills/cookbook-audit/style_guide.md`](.agent/skills/cookbook-audit/style_guide.md)：

1. **问题导向的引言**：以待解决的实际痛点或解锁的价值开篇，列出 2～4 条具体学习目标（TLOs）。
2. **清晰的前置条件**：列明所需知识、Python 版本及环境变量要求；将相关 `pip install` 合并并用 `%%capture` 抑制噪声输出。
3. **代码前后均有说明**：代码块前说明意图，关键代码块后解读输出与关键权衡；注释只解释“为什么（why）”。
4. **回扣目标的总结**：总结已完成的内容，给出迁移到读者自有工程或科研项目的建议与延伸阅读。

## Git 与 Pull Request 规范

1. **分支命名**：推荐使用 `<your-name>/<feature-description>`（例如 `alice/add-rag-cookbook`）。
2. **约定式提交（Conventional Commits）**：
   ```text
   <type>(<scope>): <subject>

   # 常用 type: feat | fix | docs | style | refactor | test | chore | ci
   feat(notebooks): add hybrid search rag guide
   fix(web): improve mobile directory layout
   docs(contributing): add git workflow section
   ```
3. **聚焦 PR**：每个 PR 聚焦一个主题，按 `.github/pull_request_template.md` 填写变更概要与自检清单。

## AI Agent 辅助工作流（`.agent/`）

本仓库在根目录提供 [`AGENTS.md`](AGENTS.md) 以及 [`.agent/`](.agent/) 目录（包含代码审阅清单、20 分制 `cookbook-audit` 审计技能、写作风格指南与常用审阅指令），支持任意主流 AI Coding Agent 直接读取并辅助自检。

## CI / CD 自动化流水线

发起 PR 或合入 `main` 后，GitHub Actions 将自动运行以下工作流：

- `verify-authors.yml`：校验 `authors.yaml` 字母序、GitHub 账号存在性、外链可达性、`registry.yaml` Schema 与路径唯一性；
- `notebook-quality.yml`：使用 Ruff 检查变更 Notebook 的代码规范与基础结构；
- `notebook-tests.yml`：运行变更 Notebook 的 `pytest` 结构与安全测试，输出 `$GITHUB_STEP_SUMMARY`（维护者还可选触发实时执行测试）；
- `notebook-diff-comment.yml`：使用 `nbdime` 在 PR 中自动生成可读 Cell Diff 评论；
- `links.yml`：使用 Lychee 检查变更 Markdown 与 Notebook 中的外链与内链有效性（并每周定时全量巡检）；
- `lint-format.yml`：检查 Python 脚本格式、Lint 与单元测试；
- `deploy-site.yml`：在 PR 阶段验证 Astro 静态站点构建，合入 `main` 后通过 SSH/rsync 自动部署至 `https://cookbook.pmtlab.cn/`。

## 安全与开源许可

- 严禁在代码、Notebook 输出或提交历史中包含任何 API Key 或隐私凭证。
- 提交贡献即表示你同意你的代码与内容遵循本仓库的 [MIT License](LICENSE)。
