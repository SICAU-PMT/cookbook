# SICAU-PMT Cookbook 写作风格指南

本指南定义高质量 Cookbook Notebook 的标准结构与正反示例，帮助作者写出清晰、可复现、对工程与科研读者真正有价值的实践指南。

---

## 1. Introduction（引言）

**目标**：围绕“要解决什么问题”与“带来什么价值”展开，而不是一上来罗列底层工具与 API。

### 推荐结构

1. **问题切入**（1～2 句）：读者在工程或科研中面临什么痛点？
2. **价值说明**（1～2 句）：解决这个问题能带来什么收益？
3. **学习目标**（2～4 条）：采用动词开头（构建、实现、评测、优化……），明确学完能做什么。
4. **延伸价值**（可选，1 句）：这一模式还能迁移到哪些场景？

### 模板

```markdown
## 引言

[2～3 句：说明实际场景中的核心痛点以及为什么难以处理。]

[1～2 句：说明本方案如何解决该问题及带来的量化或定性收益。]

**完成本指南后，你将能够：**
- [动词] [具体能力] [适用场景/约束条件]
- [动词] [具体能力] [适用场景/约束条件]
- [动词] [具体能力] [适用场景/约束条件]
```

### 正反对照

- **✅ 推荐**：「团队每天的 CI 流水线会因为脆弱测试、依赖冲突或真实 Bug 失败。人工排查哪些报错需要立刻处理往往耗费大量时间。本指南展示如何构建一个自动日志归因 Agent，将无效告警过滤掉 70% 以上。」
- **❌ 避免**：「本 Notebook 将演示如何调用 `client.chat.completions.create()` 并传入 `tools` 参数构建一个 Agent。」

---

## 2. Prerequisites & Setup（前置条件与环境准备）

明确列出运行本指南所需的**知识背景**与**工具/密钥**。

- 安装依赖时使用 `%%capture` 或 `-q` 抑制冗长的 pip 日志，并将多个包合并为一条命令。
- 使用 `python-dotenv` 加载 `.env`，**严禁**在代码中硬编码 API Key。
- 在顶部定义 `MODEL` 与 `BASE_URL` 常量，支持通过环境变量覆盖，确保示例**模型中立、易于迁移**。

### 模板

```markdown
## 前置条件

在开始之前，请确保你具备：

**知识背景：**
- 熟悉 Python 基础语法与 JSON 数据处理
- 了解基本的 HTTP / LLM API 调用概念

**环境要求：**
- Python 3.11 及以上
- 任意兼容 OpenAI 接口的模型 API Key（可在 `.env` 中配置 `PMT_API_KEY` 或 `OPENAI_API_KEY`）

## 环境配置

首先安装所需依赖：
```

```python
%%capture
%pip install -U openai python-dotenv scikit-learn
```

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.environ.get("PMT_MODEL", "gpt-4o-mini")
BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.pmtlab.cn/v1")
API_KEY = os.environ.get("PMT_API_KEY") or os.environ.get("OPENAI_API_KEY")

client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
```

### 反模式（请避免）

```python
# ❌ 拆成多条未抑制输出的 pip 命令
%pip install openai
%pip install numpy
%pip install pandas

# ❌ 硬编码密钥或在代码中直接写死占位密钥赋值
os.environ["OPENAI_API_KEY"] = "sk-xxxx"
```

---

## 3. Core Cookbook Sections（核心实践章节）

每个核心概念独立成节，遵循 **“先讲意图 → 再放代码 → 运行展示 → 解读收获”** 的节奏：

- **代码前**：用 1～3 句话交代这段代码要做什么、关键设计是什么。
- **代码中**：变量名清晰自解释，注释只写“为什么这么做（why）”。
- **代码后**：结合实际输出结果，解释关键现象、权衡与常见陷阱。
- **图示**：复杂架构或数据流鼓励配图；图片统一存放在 `notebooks/images/<topic>/` 或 `notebooks/assets/` 并使用相对路径引用。

---

## 4. Conclusion（总结与延伸）

总结必须**回扣引言的学习目标**，并给出切实可行的落地建议与下一步阅读方向。

### 正反对照

- **✅ 推荐**：列出已完成的 3～4 个关键步骤，并给出生产化/科研落地建议（例如「1. 引入可观测性指标追踪延迟与召回率；2. 结合自有数据集构建离线评测集……」）。
- **❌ 避免**：仅写一句泛泛的「以上我们演示了如何调用工具完成任务。」
