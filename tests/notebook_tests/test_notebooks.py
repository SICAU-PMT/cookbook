"""Jupyter Notebook 结构、执行状态与安全规范测试。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tests.notebook_tests.utils import (
    CellInfo,
    get_notebook_kernel_info,
    validate_all_cells_executed,
    validate_cell_execution_order,
    validate_no_error_outputs,
    validate_no_hardcoded_secrets,
)


def test_valid_json(notebook_path: Path) -> None:
    with open(notebook_path, encoding="utf-8") as f:
        json.load(f)


def test_has_cells(notebook_data: dict[str, Any]) -> None:
    assert len(notebook_data.get("cells", [])) > 0


def test_has_code_cells(notebook_data: dict[str, Any]) -> None:
    code_cells = [c for c in notebook_data.get("cells", []) if c.get("cell_type") == "code"]
    assert len(code_cells) > 0


def test_python_kernel(notebook_data: dict[str, Any]) -> None:
    info = get_notebook_kernel_info(notebook_data)
    assert info["language"].lower() == "python"


def test_all_cells_executed(notebook_cells: list[CellInfo]) -> None:
    issues = validate_all_cells_executed(notebook_cells)
    assert not issues, "\n".join(issues)


def test_cells_executed_in_order(notebook_cells: list[CellInfo]) -> None:
    issues = validate_cell_execution_order(notebook_cells)
    assert not issues, "\n".join(issues)


def test_execution_counts_start_from_one(notebook_cells: list[CellInfo]) -> None:
    counts = [
        c.execution_count
        for c in notebook_cells
        if c.cell_type == "code" and c.execution_count is not None
    ]
    if counts:
        assert min(counts) == 1


def test_no_error_outputs(notebook_cells: list[CellInfo]) -> None:
    issues = validate_no_error_outputs(notebook_cells)
    assert not issues, "\n".join(issues)


def test_no_hardcoded_api_keys(notebook_cells: list[CellInfo]) -> None:
    issues = validate_no_hardcoded_secrets(notebook_cells)
    assert not issues, "\n".join(issues)


def test_no_empty_cells(notebook_cells: list[CellInfo]) -> None:
    empty = [c.index for c in notebook_cells if c.is_empty]
    if empty:
        pytest.fail(f"发现空 cell: {empty}")
