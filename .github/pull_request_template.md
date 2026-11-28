# Pull Request 投稿说明

## 变更概要

<!-- 请简要说明本 PR 新增或修改的 Notebook 内容、适用场景及核心亮点 -->

## 变更类型

- [ ] 新增 Cookbook Notebook
- [ ] 修复现有 Notebook 问题
- [ ] 更新文档或前端站点
- [ ] CI / 校验脚本优化

## Cookbook 投稿自检清单

- [ ] 已将 `.ipynb` 放在合适的主题目录（如 `notebooks/agents/`、`notebooks/rag/` 等）
- [ ] Notebook 从新内核从头顺序执行完成，保留预期输出且无任何报错输出
- [ ] 未硬编码任何 API Key（均通过 `os.environ.get(...)` 读取）
- [ ] 已在 `authors.yaml` 添加/确认作者信息，并保持不区分大小写的字母顺序（`make sort-authors`）
- [ ] 已在 `registry.yaml` 添加对应条目（标题、简介、路径、作者、日期、分类）
- [ ] 已在本地通过 `make check` 与 `make web-build` 验证

## 本地测试说明

<!-- 简述你在本地执行过的命令和运行环境 -->
