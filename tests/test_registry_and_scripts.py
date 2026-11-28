"""验证当前仓库与临时投稿样本的作者排序、Registry Schema 及 Notebook 校验逻辑。"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from scripts.validate_authors_sorted import is_sorted, sort_authors
from scripts.validate_notebooks import validate_notebook

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_verify_registry():
    spec = importlib.util.spec_from_file_location(
        "verify_registry",
        REPO_ROOT / ".github" / "scripts" / "verify_registry.py",
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_repo_initial_empty_registry_passes() -> None:
    verify = _load_verify_registry()
    assert verify.main(["schema"], repo_root=REPO_ROOT) == 0
    assert verify.main(["registry"], repo_root=REPO_ROOT) == 0
    assert verify.main(["paths"], repo_root=REPO_ROOT) == 0


def test_authors_sorting_check_and_fix(tmp_path: Path) -> None:
    authors_file = tmp_path / "authors.yaml"
    unsorted = {
        "zhao": {"name": "Zhao"},
        "alice": {"name": "Alice"},
        "Bob": {"name": "Bob"},
    }
    assert not is_sorted(unsorted)
    sort_authors(unsorted, path=authors_file)
    from scripts.validate_authors_sorted import load_authors

    loaded = load_authors(authors_file)
    assert list(loaded.keys()) == ["alice", "Bob", "zhao"]
    assert is_sorted(loaded)


def test_submission_fixture_validation(tmp_path: Path) -> None:
    """模拟一位投稿者提交 notebook + authors.yaml + registry.yaml 的完整校验流程。"""
    verify = _load_verify_registry()

    github_dir = tmp_path / ".github"
    github_dir.mkdir()
    for schema_name in ("authors_schema.json", "registry_schema.json"):
        (github_dir / schema_name).write_text(
            (REPO_ROOT / ".github" / schema_name).read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    nb_dir = tmp_path / "notebooks" / "agents"
    nb_dir.mkdir(parents=True)
    nb_path = nb_dir / "hello_agent.ipynb"
    nb_payload = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": ["# 构建第一个工具调用 Agent\n", "演示基础用法。"],
            },
            {
                "cell_type": "code",
                "execution_count": 1,
                "metadata": {},
                "outputs": [{"output_type": "stream", "name": "stdout", "text": ["ok\n"]}],
                "source": ["print('ok')"],
            },
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    nb_path.write_text(json.dumps(nb_payload), encoding="utf-8")

    (tmp_path / "authors.yaml").write_text(
        "octocat:\n  name: Octocat\n  website: https://github.com/octocat\n",
        encoding="utf-8",
    )
    (tmp_path / "registry.yaml").write_text(
        "- title: 构建第一个工具调用 Agent\n"
        "  description: 演示从零搭建工具调用循环的最小示例。\n"
        "  path: notebooks/agents/hello_agent.ipynb\n"
        "  authors:\n"
        "    - octocat\n"
        "  date: '2026-11-28'\n"
        "  categories:\n"
        "    - Agent Patterns\n"
        "  featured: true\n",
        encoding="utf-8",
    )

    assert validate_notebook(nb_path) == []
    assert verify.main(["schema"], repo_root=tmp_path) == 0
    assert verify.main(["registry"], repo_root=tmp_path) == 0
    assert verify.main(["paths"], repo_root=tmp_path) == 0
