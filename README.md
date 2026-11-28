# SICAU-PMT Cookbook

四川农业大学社团 **Prometheus Lab（SICAU-PMT）** 开源工程与科研实践食谱，采用基于 GitHub Pull Request 的开放投稿工作流：同学们只需向仓库提交可复现的 Jupyter Notebook（`.ipynb`）并登记作者与索引元数据，通过自动化检验（CI）与审阅合入后，站点会自动生成并上线部署在文章阅读页。

> 网站情况：当前仓库已完成前端站点、字体排版、PR 自动校验与 Pages 部署脚手架搭建；文章列表暂为空，欢迎提交第一篇投稿。

## 如何投稿

详细投稿规范请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。


## 仓库结构

```text
.
├── authors.yaml                 # 作者数据库（GitHub 用户名 -> 名称、主页、头像）
├── registry.yaml                # 文章索引目录（驱动网站首页与详情页生成）
├── notebooks/                   # 投稿 Notebook 存放目录（按主题分目录）
├── scripts/                     # 本地校验与字体切分脚本
│   ├── validate_notebooks.py
│   ├── validate_authors_sorted.py
│   └── setup_fonts.py
├── tests/                       # pytest 自动化校验测试套件
├── web/                         # Astro 静态网站前端
│   └── public/fonts/            # PMT Serif CJK unicode-range 分片
│   └── src/
│       ├── components/          # AnchorHoverCards 推荐卡片、目录检索列表
│       ├── lib/cookbooks.ts     # YAML 解析 + .ipynb 渲染器（Shiki + KaTeX + Marked）
│       └── pages/               # 首页、Notebook 详情页、投稿指南与 YAML 生成器
└── .github/
    ├── authors_schema.json      # authors.yaml JSON Schema
    ├── registry_schema.json     # registry.yaml JSON Schema
    ├── scripts/verify_registry.py
    └── workflows/               # 作者校验、Notebook 质量、Diff 评论、Lint 与 Pages 部署
```

## 快速开始

### 1. Python 校验环境

```bash
uv sync --dev
make check
make test
```

### 2. 前端站点预览与构建

```bash
cd web
npm install
npm run dev      # 本地预览 http://localhost:4321
npm run build    # 构建静态产物至 web/dist
```

如需重新切分或更新站点衬线字体 WOFF2 分片：

```bash
make setup-fonts
```


## 许可与致谢

- 代码与平台框架采用 [MIT License](LICENSE)，由四川农业大学 **PMT-Web团队** 构建并维护；
- 站点采用的***中英混排衬线字体***分片遵循 SIL OFL 1.1 及上游权利声明（详见 `web/public/fonts/OFL.txt`、`web/public/fonts/FONTLOG.txt` 与 `web/public/fonts/LICENSE-FONT.txt`），**由衷感谢**字体创作者开源并允许我们使用。

