#!/usr/bin/env python3
"""验证 Jupyter Notebook 结构、输出和基础安全规范。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SECRET_PATTERNS = [
    (re.compile(r"sk-ant-[a-zA-Z0-9_-]{20,}"), "疑似硬编码 API Key (sk-ant-...)"),
    (re.compile(r"sk-[a-zA-Z0-9]{24,}"), "疑似硬编码 API Key (sk-...)"),
    (re.compile(r"ghp_[a-zA-Z0-9]{30,}"), "疑似硬编码 GitHub Token (ghp_...)"),
]


def validate_notebook(path: Path) -> list[str]:
    """校验单个 notebook 文件并返回问题列表。"""
    issues: list[str] = []

    try:
        with open(path, encoding="utf-8") as f:
            nb = json.load(f)
    except json.JSONDecodeError as exc:
        return [f"无效的 JSON 格式: {exc}"]

    cells = nb.get("cells")
    if not isinstance(cells, list) or not cells:
        return ["Notebook 不包含任何 cell"]

    code_cells = [c for c in cells if c.get("cell_type") == "code"]
    if not code_cells:
        issues.append("Notebook 至少需要包含一个 code cell")

    metadata = nb.get("metadata", {})
    kernelspec = metadata.get("kernelspec", {})
    if not kernelspec or not kernelspec.get("name"):
        issues.append("缺少 metadata.kernelspec 信息")

    for i, cell in enumerate(cells):
        source = cell.get("source", "")
        source_text = "".join(source) if isinstance(source, list) else str(source)

        if not source_text.strip():
            issues.append(f"Cell {i}: 发现空 cell，请删除或补充内容")

        for pattern, message in SECRET_PATTERNS:
            if pattern.search(source_text):
                issues.append(f"Cell {i}: {message}，请改用环境变量读取")

        if cell.get("cell_type") == "code":
            for output in cell.get("outputs", []):
                if output.get("output_type") == "error":
                    ename = output.get("ename", "Error")
                    issues.append(f"Cell {i}: 包含错误输出 ({ename})，提交前请修复并重新运行")

                output_text = json.dumps(output, ensure_ascii=False)
                for pattern, message in SECRET_PATTERNS:
                    if pattern.search(output_text):
                        issues.append(f"Cell {i} 输出: {message}")

    return issues


def main() -> None:
    notebooks = [Path(arg) for arg in sys.argv[1:] if arg.endswith(".ipynb")]

    if not notebooks:
        print("未传入 .ipynb 文件，跳过校验。")
        sys.exit(0)

    has_issues = False
    for notebook in notebooks:
        if not notebook.exists():
            has_issues = True
            print(f"\n❌ {notebook}: 文件不存在")
            continue
        issues = validate_notebook(notebook)
        if issues:
            has_issues = True
            print(f"\n❌ {notebook}:")
            for issue in issues:
                print(f"  - {issue}")

    if not has_issues:
        print(f"✅ 全部 {len(notebooks)} 个 notebook 校验通过")
    else:
        print("\n❌ 发现以上问题，请在提交前修复。")

    sys.exit(1 if has_issues else 0)


if __name__ == "__main__":
    main()
