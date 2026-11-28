#!/usr/bin/env python3
"""
校验 authors.yaml 与 registry.yaml 的完整性和规范性：
1. JSON Schema 校验
2. GitHub 用户名与 website/avatar URL 可达性校验
3. registry.yaml 引用的作者是否均存在于 authors.yaml
4. registry.yaml 引用的 notebook 路径是否存在，且 slug 无冲突

用法:
    python .github/scripts/verify_registry.py [all|authors|paths|registry|schema]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import requests
import yaml

try:
    from jsonschema import ValidationError, validate

    HAS_JSONSCHEMA = True
except ImportError:
    HAS_JSONSCHEMA = False


def check_github_handle(username: str) -> tuple[bool, str | None]:
    """验证 GitHub 账号是否存在。"""
    try:
        resp = requests.head(
            f"https://github.com/{username}",
            timeout=10,
            allow_redirects=True,
            headers={"User-Agent": "SICAU-PMT-Cookbook-Validator"},
        )
        if resp.status_code == 404:
            return False, "GitHub 用户不存在 (404)"
        if resp.status_code >= 400:
            return False, f"HTTP {resp.status_code}"
        return True, None
    except requests.RequestException as exc:
        return False, str(exc)


def check_url(url: str) -> tuple[bool, str | None]:
    """验证 URL 是否可访问。"""
    if "x.com" in url or "twitter.com" in url:
        return True, "已跳过 (X/Twitter 限制 HEAD 请求)"

    try:
        resp = requests.head(
            url,
            timeout=10,
            allow_redirects=True,
            headers={"User-Agent": "SICAU-PMT-Cookbook-Validator"},
        )
        if resp.status_code == 405:
            resp = requests.get(
                url,
                timeout=10,
                allow_redirects=True,
                stream=True,
                headers={"User-Agent": "SICAU-PMT-Cookbook-Validator"},
            )
        if resp.status_code >= 400:
            return False, f"HTTP {resp.status_code}"
        return True, None
    except requests.RequestException as exc:
        return False, str(exc)


def verify_authors(authors: dict[str, Any]) -> tuple[list[str], list[str]]:
    """校验作者 GitHub 账号与外链 URL。"""
    failed_handles: list[str] = []
    failed_urls: list[str] = []

    if not authors:
        print("authors.yaml 当前为空，跳过在线账号校验。")
        return failed_handles, failed_urls

    print("=== 校验作者 GitHub 账号 ===\n")
    for username in authors:
        ok, err = check_github_handle(username)
        if not ok:
            failed_handles.append(f"{username} ({err})")
            print(f"  ❌ {username}: {err}")
        else:
            print(f"  ✓ {username}")

    print("\n=== 校验作者外链与头像 URL ===\n")
    for username, details in authors.items():
        if "website" in details:
            url = details["website"]
            ok, err = check_url(url)
            if not ok:
                failed_urls.append(f"{username}.website: {url} ({err})")
                print(f"  ❌ {username}.website: {url} ({err})")
            elif err:
                print(f"  ⊘ {username}.website {err}: {url}")
            else:
                print(f"  ✓ {username}.website OK")

        if "avatar" in details:
            url = details["avatar"]
            ok, err = check_url(url)
            if not ok:
                failed_urls.append(f"{username}.avatar: {url} ({err})")
                print(f"  ❌ {username}.avatar: {url} ({err})")
            elif err:
                print(f"  ⊘ {username}.avatar {err}: {url}")
            else:
                print(f"  ✓ {username}.avatar OK")

    return failed_handles, failed_urls


def verify_registry_authors(registry: list[dict[str, Any]], authors: dict[str, Any]) -> list[str]:
    """校验 registry.yaml 中引用的作者是否全部已在 authors.yaml 中定义。"""
    missing_authors: list[str] = []
    registry_authors = {author for entry in registry for author in entry.get("authors", [])}

    print(f"\n=== 校验索引作者引用（共 {len(registry_authors)} 位） ===\n")
    for author in sorted(registry_authors):
        if author not in authors:
            missing_authors.append(author)
            print(f"  ❌ 作者 '{author}' 未在 authors.yaml 中登记")
        else:
            print(f"  ✓ {author}")

    return missing_authors


def derive_slug(entry: dict[str, Any]) -> str:
    """生成与前端一致的 slug，用于检查冲突。"""
    if entry.get("slug"):
        return str(entry["slug"])
    path = str(entry.get("path", ""))
    stem = path.removesuffix(".ipynb").replace("/", "-").replace("_", "-").lower()
    return "-".join(part for part in stem.split("-") if part)


def verify_paths(registry: list[dict[str, Any]], repo_root: Path) -> list[str]:
    """校验 registry.yaml 中的路径存在性及 slug 唯一性。"""
    missing_paths: list[str] = []
    seen_slugs: dict[str, str] = {}

    print(f"\n=== 校验 Notebook 路径与 Slug（共 {len(registry)} 篇） ===\n")
    for entry in registry:
        path = entry.get("path")
        title = entry.get("title", "Unknown")
        if not path:
            missing_paths.append(f"缺少 path 字段 (title: {title})")
            print(f"  ❌ 缺少 path 字段: {title}")
            continue

        full_path = repo_root / path
        if not full_path.exists():
            missing_paths.append(f"{path} (title: {title})")
            print(f"  ❌ 文件不存在: {path}")
            continue

        slug = derive_slug(entry)
        if slug in seen_slugs:
            missing_paths.append(f"slug '{slug}' 冲突: {seen_slugs[slug]} 与 {path}")
            print(f"  ❌ slug '{slug}' 冲突: {seen_slugs[slug]} 与 {path}")
        else:
            seen_slugs[slug] = path
            print(f"  ✓ {path} -> /recipes/{slug}")

    return missing_paths


def verify_schemas(repo_root: Path, authors: Any, registry: Any) -> list[str]:
    """使用 JSON Schema 验证 authors.yaml 与 registry.yaml。"""
    if not HAS_JSONSCHEMA:
        print("\n⚠️ 未安装 jsonschema，跳过 Schema 校验")
        return []

    errors: list[str] = []
    print("\n=== 校验 JSON Schema ===\n")

    authors_schema_path = repo_root / ".github" / "authors_schema.json"
    if authors_schema_path.exists():
        try:
            schema = json.loads(authors_schema_path.read_text(encoding="utf-8"))
            validate(instance=authors, schema=schema)
            print("  ✓ authors.yaml 符合 Schema")
        except ValidationError as exc:
            loc = ".".join(str(p) for p in exc.path) or "root"
            errors.append(f"authors.yaml: {exc.message} (at {loc})")
            print(f"  ❌ authors.yaml Schema 校验失败: {exc.message}")

    registry_schema_path = repo_root / ".github" / "registry_schema.json"
    if registry_schema_path.exists():
        try:
            schema = json.loads(registry_schema_path.read_text(encoding="utf-8"))
            validate(instance=registry, schema=schema)
            print("  ✓ registry.yaml 符合 Schema")
        except ValidationError as exc:
            loc = ".".join(str(p) for p in exc.path) or "root"
            errors.append(f"registry.yaml: {exc.message} (at {loc})")
            print(f"  ❌ registry.yaml Schema 校验失败: {exc.message}")

    return errors


def load_yaml_files(
    repo_root: Path, need_authors: bool, need_registry: bool
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    authors: dict[str, Any] = {}
    registry: list[dict[str, Any]] = []

    if need_authors:
        raw_authors = yaml.safe_load((repo_root / "authors.yaml").read_text(encoding="utf-8"))
        authors = raw_authors if raw_authors is not None else {}

    if need_registry:
        raw_registry = yaml.safe_load((repo_root / "registry.yaml").read_text(encoding="utf-8"))
        registry = raw_registry if raw_registry is not None else []

    return authors, registry


def main(argv: list[str] | None = None, repo_root: Path | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    command = args[0] if args else "all"

    if command not in {"all", "authors", "paths", "registry", "schema"}:
        print(f"未知命令: {command}")
        print(__doc__)
        return 1

    root = repo_root or Path(__file__).resolve().parent.parent.parent
    authors, registry = load_yaml_files(
        root,
        need_authors=command in {"all", "authors", "registry", "schema"},
        need_registry=command in {"all", "paths", "registry", "schema"},
    )

    failed_handles: list[str] = []
    failed_urls: list[str] = []
    missing_authors: list[str] = []
    missing_paths: list[str] = []
    schema_errors: list[str] = []

    if command in {"all", "authors"}:
        failed_handles, failed_urls = verify_authors(authors)

    if command in {"all", "registry"}:
        missing_authors = verify_registry_authors(registry, authors)

    if command in {"all", "paths"}:
        missing_paths = verify_paths(registry, root)

    if command in {"all", "schema"}:
        schema_errors = verify_schemas(root, authors, registry)

    has_failures = any([failed_handles, failed_urls, missing_authors, missing_paths, schema_errors])
    if has_failures:
        print("\n❌ 校验未通过，请根据上述提示修复。")
        return 1

    print("\n✓ 全部校验通过！")
    return 0


if __name__ == "__main__":
    sys.exit(main())
