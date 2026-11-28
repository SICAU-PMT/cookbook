"""Pytest hooks and fixtures for SICAU-PMT Cookbook notebook validation."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from tests.notebook_tests.utils import CellInfo, load_notebook, parse_notebook_cells

if TYPE_CHECKING:
    from _pytest.config import Config
    from _pytest.reports import TestReport
    from _pytest.terminal import TerminalReporter

_notebook_failures: dict[str, set[str]] = defaultdict(set)

_ISSUE_NAMES = {
    "all_cells_executed": "unexecuted cells",
    "cells_executed_in_order": "out-of-order execution",
    "execution_counts_start_from_one": "stale kernel",
    "no_error_outputs": "error outputs",
    "no_hardcoded_api_keys": "hardcoded API key",
    "python_kernel": "non-Python kernel",
    "valid_json": "invalid JSON",
    "has_cells": "no cells",
    "has_code_cells": "no code cells",
}


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--notebook", action="store", default=None, help="单个 notebook 路径")
    parser.addoption("--notebook-dir", action="store", default=None, help="指定目录")


def _discover_notebooks(config: pytest.Config) -> list[Path]:
    repo_root = Path(__file__).resolve().parent.parent.parent
    single = config.getoption("--notebook")
    target_dir = config.getoption("--notebook-dir")

    if single:
        candidate = repo_root / single
        return [candidate] if candidate.exists() else []

    base = (repo_root / target_dir) if target_dir else repo_root
    return sorted(
        p
        for p in base.rglob("*.ipynb")
        if not any(
            part.startswith(".") or part in {"node_modules", "test_outputs"} for part in p.parts
        )
    )


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "notebook_path" not in metafunc.fixturenames:
        return

    repo_root = Path(__file__).resolve().parent.parent.parent
    paths = _discover_notebooks(metafunc.config)
    if not paths:
        metafunc.parametrize(
            "notebook_path",
            [pytest.param(None, marks=pytest.mark.skip(reason="仓库暂无 .ipynb 投稿文件"))],
            ids=["empty"],
        )
        return

    ids = [str(p.relative_to(repo_root)) for p in paths]
    metafunc.parametrize("notebook_path", paths, ids=ids)


@pytest.fixture
def notebook_data(notebook_path: Path) -> dict[str, Any]:
    with open(notebook_path, encoding="utf-8") as f:
        json.load(f)
    return load_notebook(notebook_path)


@pytest.fixture
def notebook_cells(notebook_data: dict[str, Any]) -> list[CellInfo]:
    return parse_notebook_cells(notebook_data)


def _extract_notebook_path(nodeid: str) -> str | None:
    match = re.search(r"\[([^\]]+\.ipynb)\]", nodeid)
    return match.group(1) if match else None


def _extract_test_name(nodeid: str) -> str:
    match = re.search(r"::test_(\w+)\[", nodeid)
    return match.group(1) if match else "unknown"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo) -> None:
    outcome = yield
    report: TestReport = outcome.get_result()
    if report.when == "call" and report.failed:
        notebook = _extract_notebook_path(item.nodeid)
        if notebook:
            test_name = _extract_test_name(item.nodeid)
            _notebook_failures[notebook].add(_ISSUE_NAMES.get(test_name, test_name))


def pytest_terminal_summary(
    terminalreporter: TerminalReporter, exitstatus: int, config: Config
) -> None:
    if not _notebook_failures:
        return
    tr = terminalreporter
    tr.write_sep("=", "NOTEBOOK FAILURE SUMMARY", bold=True, yellow=True)
    for nb, issues in sorted(_notebook_failures.items()):
        tr.write(f"  {nb}: {', '.join(sorted(issues))}\n", red=True)
    _notebook_failures.clear()


def pytest_configure(config: Config) -> None:
    _notebook_failures.clear()
