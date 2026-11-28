#!/usr/bin/env python3
"""校验并可选自动整理 authors.yaml 的字母顺序（不区分大小写）。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

AUTHORS_FILE = Path(__file__).parent.parent / "authors.yaml"

HEADER = """\
# yaml-language-server: $schema=./.github/authors_schema.json
# 作者信息映射表：GitHub 用户名 -> 作者详情
# 请保持键名（GitHub 用户名）按字母顺序排列（不区分大小写），可通过 `make sort-authors` 自动整理。

"""


def load_authors(path: Path = AUTHORS_FILE) -> dict[str, Any]:
    """读取 authors.yaml。"""
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError("authors.yaml 根节点必须是映射（dict）")
    return data


def is_sorted(data: dict[str, Any]) -> bool:
    """检查键是否按不区分大小写的字母顺序排列。"""
    keys = list(data.keys())
    return keys == sorted(keys, key=str.lower)


def sort_authors(data: dict[str, Any], path: Path = AUTHORS_FILE, check_only: bool = False) -> bool:
    """按字母序写入 authors.yaml；返回是否有变更。"""
    sorted_data = dict(sorted(data.items(), key=lambda x: x[0].lower()))

    if check_only:
        return list(data.keys()) != list(sorted_data.keys())

    with open(path, "w", encoding="utf-8") as f:
        f.write(HEADER)
        if sorted_data:
            yaml.dump(sorted_data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        else:
            f.write("{}\n")

    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate or fix authors.yaml sorting")
    parser.add_argument("--fix", action="store_true", help="自动按字母顺序重写 authors.yaml")
    parser.add_argument("--file", type=Path, default=AUTHORS_FILE, help="指定 authors.yaml 路径")
    args = parser.parse_args()

    data = load_authors(args.file)
    if not data:
        print("authors.yaml 当前为空，排序校验通过。")
        sys.exit(0)

    if is_sorted(data):
        print("authors.yaml 已按字母序排列。")
        sys.exit(0)

    if args.fix:
        sort_authors(data, path=args.file)
        print("已自动整理 authors.yaml 排序。")
        sys.exit(0)

    keys = list(data.keys())
    expected = sorted(keys, key=str.lower)
    print("❌ authors.yaml 未按不区分大小写的字母序排列：")
    for idx, (got, exp) in enumerate(zip(keys, expected, strict=False)):
        if got != exp:
            print(f"  第 {idx + 1} 项: 当前为 '{got}'，应为 '{exp}'")
    print("请运行 `make sort-authors` 自动修复。")
    sys.exit(1)


if __name__ == "__main__":
    main()
