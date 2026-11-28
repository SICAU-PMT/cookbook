---
description: 将新 Notebook 登记到 authors.yaml 与 registry.yaml
---

为指定的 Jupyter Notebook 在 `registry.yaml` 中新增条目（如为新作者则同步登记 `authors.yaml`）。

## 执行步骤

1. **读取 Notebook**：查看目标 `.ipynb` 的标题、引言与核心内容。
2. **检查作者是否存在于 `authors.yaml`**：
   - 确认作者的 GitHub 用户名。
   - 若尚未登记，向作者确认以下字段并写入 `authors.yaml`（随后运行 `make sort-authors` 保持不区分大小写的字母序）：
     - `name`: 展示姓名或昵称
     - `website`: GitHub 主页或个人网站
     - `avatar`: 默认 `https://github.com/<username>.png`
     - `affiliation`: 可选，如 `SICAU Prometheus Lab`
3. **生成 `registry.yaml` 条目**：
   - `title`: 简明准确的中文或英文标题
   - `description`: 1～2 句话概括解决的问题与收获
   - `path`: 相对仓库根目录的 `.ipynb` 路径（如 `notebooks/tool_use/example.ipynb`）
   - `authors`: GitHub 用户名列表
   - `date`: `'YYYY-MM-DD'` 格式日期
   - `categories`: 从 `.github/registry_schema.json` 允许的 15 个分类中选 1～2 项：
     - `Agent Patterns`
     - `Tools`
     - `RAG & Retrieval`
     - `Prompt Engineering`
     - `Evals`
     - `Multimodal`
     - `Fine-Tuning`
     - `Observability`
     - `Responses`
     - `Skills`
     - `Thinking`
     - `Integrations`
     - `Cybersecurity`
     - `Workflows & SDK`
     - `Research Notes`
   - `featured`: 可选布尔值
   - `difficulty`: 可选（`beginner` | `intermediate` | `advanced`）
   - `tags`: 可选关键词列表
4. **本地校验**：
   - 运行 `make sort-authors && make check` 验证 Schema、路径与 Slug 唯一性。
