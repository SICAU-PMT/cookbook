"""Notebook 校验与测试核心工具函数。"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SECRET_PATTERNS = [
    re.compile(r"sk-ant-[a-zA-Z0-9_-]{20,}"),
    re.compile(r"sk-[a-zA-Z0-9]{24,}"),
    re.compile(r"ghp_[a-zA-Z0-9]{30,}"),
]


@dataclass
class CellInfo:
    index: int
    cell_type: str
    execution_count: int | None
    source: str
    outputs: list[dict[str, Any]]
    has_error_output: bool = False
    is_empty: bool = False


def load_notebook(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def parse_notebook_cells(notebook: dict[str, Any]) -> list[CellInfo]:
    cells: list[CellInfo] = []
    for i, cell in enumerate(notebook.get("cells", [])):
        raw_source = cell.get("source", [])
        source = "".join(raw_source) if isinstance(raw_source, list) else str(raw_source)
        outputs = cell.get("outputs", [])
        has_error = any(out.get("output_type") == "error" for out in outputs)
        cells.append(
            CellInfo(
                index=i,
                cell_type=cell.get("cell_type", "unknown"),
                execution_count=cell.get("execution_count"),
                source=source,
                outputs=outputs,
                has_error_output=has_error,
                is_empty=not source.strip(),
            )
        )
    return cells


def validate_cell_execution_order(cells: list[CellInfo]) -> list[str]:
    issues: list[str] = []
    code_cells = [c for c in cells if c.cell_type == "code"]
    exec_counts = [c.execution_count for c in code_cells if c.execution_count is not None]
    if not exec_counts:
        return issues

    for i in range(1, len(exec_counts)):
        if exec_counts[i] < exec_counts[i - 1]:
            issues.append(f"执行顺序乱序: {exec_counts[i]} 出现在 {exec_counts[i - 1]} 之后")

    expected = exec_counts[0]
    for count in exec_counts:
        if count != expected:
            issues.append(f"执行计数不连续: 期望 {expected}，实际 {count}")
        expected = count + 1

    return issues


def _has_executable_code(source: str) -> bool:
    return any(line.strip() and not line.lstrip().startswith("#") for line in source.splitlines())


def validate_all_cells_executed(cells: list[CellInfo]) -> list[str]:
    issues: list[str] = []
    for c in cells:
        if (
            c.cell_type == "code"
            and not c.is_empty
            and _has_executable_code(c.source)
            and c.execution_count is None
        ):
            issues.append(f"Cell {c.index} 未执行")
    return issues


def validate_no_error_outputs(cells: list[CellInfo]) -> list[str]:
    issues: list[str] = []
    for c in cells:
        if c.has_error_output:
            issues.append(f"Cell {c.index} 存在错误输出")
    return issues


def validate_no_hardcoded_secrets(cells: list[CellInfo]) -> list[str]:
    issues: list[str] = []
    for c in cells:
        for pat in SECRET_PATTERNS:
            if pat.search(c.source):
                issues.append(f"Cell {c.index} 疑似包含硬编码密钥")
    return issues


def get_notebook_kernel_info(notebook: dict[str, Any]) -> dict[str, Any]:
    metadata = notebook.get("metadata", {})
    kernelspec = metadata.get("kernelspec", {})
    language_info = metadata.get("language_info", {})
    return {
        "name": kernelspec.get("name", ""),
        "language": kernelspec.get("language") or language_info.get("name", ""),
    }
