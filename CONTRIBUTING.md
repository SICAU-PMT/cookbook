# 投稿指南（Contributing to SICAU-PMT Cookbook）

感谢你向 **SICAU-PMT Cookbook** 投稿！通过 GitHub Pull Request 审核可运行的 Jupyter Notebook 与元数据索引。

## 环境准备

- Python `>= 3.11` 与 [uv](https://docs.astral.sh/uv/)
- Node.js `>= 20`（用于本地预览前端页面渲染效果）

```bash
uv sync --dev
uv run pre-commit install   # 可选：启用提交前自动检查
```

## 投稿四步流程

### 第一步：编写并验证 `.ipynb`

1. 在 `notebooks/` 下选择或新建主题目录（例如 `notebooks/agents/`、`notebooks/rag/`、`notebooks/evals/`、`notebooks/tool_use/`）。
2. **禁止硬编码任何密钥**：通过 `os.environ.get("PMT_API_KEY")` 或 `os.environ.get("OPENAI_API_KEY")` 读取密钥（可参考 `.env.example`）。
3. **保留干净的顺序执行结果**：在提交前重启内核并 `Run All Cells`，确保：
   - 所有代码 Cell 均有执行计数（从 `1` 开始连续递增）；
   - 保留清晰可复现的预期输出；
   - 不包含 `error` 类型输出，不残留空 Cell。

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

在根目录 [`registry.yaml`](registry.yaml) 中添加对应条目：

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
make web-build    # 构建前端页面，验证 .ipynb Markdown / 公式 / 图表渲染
```

确认无误后推送分支并提交 Pull Request。GitHub Actions 将自动完成：
- `verify-authors.yml`：校验 GitHub 账号存在性、外链可达性及 Schema；
- `notebook-quality.yml`：校验 Notebook 格式、执行顺序与 Ruff 规范；
- `notebook-diff-comment.yml`：自动生成 `nbdime` 可读 Diff 方便审阅；
- `deploy-pages.yml`：在 PR 阶段验证站点构建，合入 `main` 后自动发布站点。
