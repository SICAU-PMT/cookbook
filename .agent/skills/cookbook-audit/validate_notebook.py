#!/usr/bin/env python3
"""
SICAU-PMT Cookbook Notebook 自动化审计脚本。
在人工审阅前运行，自动检测常见问题并生成无输出的 Markdown 审阅稿。

用法:
    uv run python .agent/skills/cookbook-audit/validate_notebook.py <notebook.ipynb>

退出码:
    0 - 未发现阻塞性问题（可能包含建议级警告）
    1 - 发现必须修复的阻塞性问题
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SECRET_PATTERNS: dict[str, str] = {
    "Anthropic API key": r"sk-ant-[a-zA-Z0-9_-]{20,}",
    "OpenAI / Generic API key": r"sk-[a-zA-Z0-9]{24,}",
    "GitHub Token": r"gh[pousr]_[a-zA-Z0-9]{30,}",
    "Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "Generic hardcoded secret": r'(?i)(api_key|secret|password|token)\s*=\s*["\'](?!your_|<|xxx|placeholder|test)[a-zA-Z0-9_\-/.]{20,}["\']',
}


class NotebookAuditor:
    """对单个 Jupyter Notebook 执行质量审计并生成 Markdown 审阅稿。"""

    def __init__(self, notebook_path: str | Path) -> None:
        self.notebook_path = Path(notebook_path)
        self.issues: list[str] = []
        self.warnings: list[str] = []
        self.markdown_output: Path | None = None

        if not self.notebook_path.exists():
            raise FileNotFoundError(f"Notebook not found: {self.notebook_path}")

        with open(self.notebook_path, encoding="utf-8") as f:
            self.nb = json.load(f)

        self.cells: list[dict] = self.nb.get("cells", [])

    @staticmethod
    def get_cell_source(cell: dict) -> str:
        source = cell.get("source", [])
        return "".join(source) if isinstance(source, list) else str(source)

    def convert_to_markdown(self) -> Path | None:
        """将 notebook 转换为不含输出的 markdown 存入 tmp/，便于快速通读。"""
        skill_dir = Path(__file__).parent
        temp_dir = skill_dir / "tmp"
        temp_dir.mkdir(exist_ok=True)
        output_file = temp_dir / f"{self.notebook_path.stem}_review.md"

        cmd = [
            sys.executable,
            "-m",
            "jupyter",
            "nbconvert",
            "--to",
            "markdown",
            "--output",
            str(output_file.resolve()),
            "--no-prompt",
            "--TemplateExporter.exclude_output=True",
            str(self.notebook_path.resolve()),
        ]
        try:
            subprocess.run(cmd, capture_output=True, text=True, check=True)
            self.markdown_output = output_file
            return output_file
        except Exception as exc:
            self.warnings.append(f"Markdown 审阅稿生成跳过（nbconvert 不可用或执行失败）: {exc}")
            return None

    def check_hardcoded_secrets(self) -> None:
        """检查代码与输出中是否包含硬编码密钥。"""
        for i, cell in enumerate(self.cells):
            source = self.get_cell_source(cell)
            for secret_type, pattern in SECRET_PATTERNS.items():
                if re.search(pattern, source):
                    self.issues.append(f"Cell {i}: 检测到疑似硬编码 {secret_type}，请改用环境变量")

            if cell.get("cell_type") == "code":
                for output in cell.get("outputs", []):
                    output_text = json.dumps(output, ensure_ascii=False)
                    for secret_type, pattern in SECRET_PATTERNS.items():
                        if re.search(pattern, output_text):
                            self.issues.append(
                                f"Cell {i} 输出: 检测到疑似泄露 {secret_type}，请清理输出"
                            )

    def check_execution_and_errors(self) -> None:
        """检查错误输出与空 Cell。"""
        for i, cell in enumerate(self.cells):
            source = self.get_cell_source(cell)
            if not source.strip():
                self.issues.append(f"Cell {i}: 发现空 Cell，请删除或补充内容")
            if cell.get("cell_type") == "code":
                for output in cell.get("outputs", []):
                    if output.get("output_type") == "error":
                        ename = output.get("ename", "Error")
                        self.issues.append(f"Cell {i}: 包含错误输出 ({ename})，提交前请修复重跑")

    def check_introduction(self) -> None:
        """检查首 Cell 是否为完整的 Markdown 引言。"""
        if not self.cells:
            self.issues.append("Notebook 为空，不包含任何 Cell")
            return

        first_cell = self.cells[0]
        if first_cell.get("cell_type") != "markdown":
            self.issues.append("第一个 Cell 不是 Markdown（应以问题导向的引言开篇）")
            return

        intro_text = self.get_cell_source(first_cell)
        if len(intro_text.strip()) < 120:
            self.warnings.append(
                "引言偏短（< 120 字符），建议补充问题背景、价值说明与 2～4 条学习目标"
            )

        has_prereq = bool(
            re.search(
                r"prerequisite|requirement|前置|环境|准备|require",
                "".join(
                    self.get_cell_source(c)
                    for c in self.cells[:4]
                    if c.get("cell_type") == "markdown"
                ),
                re.IGNORECASE,
            )
        )
        if not has_prereq:
            self.warnings.append("前几个 Markdown Cell 未提及前置条件或环境准备")

    def check_pip_install_output(self) -> None:
        """检查 pip install 是否抑制冗长输出。"""
        for i, cell in enumerate(self.cells):
            if cell.get("cell_type") != "code":
                continue
            source = self.get_cell_source(cell)
            if "pip install" in source and "%%capture" not in source and " -q" not in source:
                self.warnings.append(
                    f"Cell {i}: pip install 未抑制输出（建议使用 %%capture 或 -q）"
                )

    def check_code_explanations(self) -> None:
        """检查是否存在连续多个代码块缺少说明文字。"""
        prev_type: str | None = None
        for i, cell in enumerate(self.cells):
            ctype = cell.get("cell_type")
            if ctype == "code" and prev_type == "code":
                source = self.get_cell_source(cell).strip()
                if source and not source.startswith("#"):
                    self.warnings.append(
                        f"Cell {i}: 连续出现两个代码 Cell，建议在代码块前补充 Markdown 解释"
                    )
            prev_type = ctype

    def check_model_constant(self) -> None:
        """如果 Notebook 中调用了模型参数，建议在顶部定义 MODEL 常量。"""
        has_model_kw = False
        has_model_const = False
        const_pattern = re.compile(r"\b(MODEL|MODEL_NAME|DEFAULT_MODEL)\s*=")
        kw_pattern = re.compile(r"\bmodel\s*=\s*[\"'][^\"']+[\"']")

        for idx, cell in enumerate(self.cells):
            if cell.get("cell_type") != "code":
                continue
            source = self.get_cell_source(cell)
            if idx < 8 and const_pattern.search(source):
                has_model_const = True
            if kw_pattern.search(source):
                has_model_kw = True

        if has_model_kw and not has_model_const:
            self.warnings.append(
                "检测到多处/直接硬编码 model='...'，建议在顶部统一定义 MODEL 常量并支持环境变量覆盖"
            )

    def check_conclusion(self) -> None:
        """检查末尾是否存在总结段落。"""
        if len(self.cells) < 3:
            return
        last_md = None
        for cell in reversed(self.cells[-5:]):
            if cell.get("cell_type") == "markdown":
                last_md = self.get_cell_source(cell).strip()
                break
        if not last_md:
            self.warnings.append("末尾未找到总结（Conclusion / Recap）Markdown 段落")
        elif len(last_md) < 80:
            self.warnings.append("末尾总结段落偏简短，建议回扣学习目标并给出延伸应用建议")

    def run_all_checks(self) -> None:
        self.check_hardcoded_secrets()
        self.check_execution_and_errors()
        self.check_introduction()
        self.check_pip_install_output()
        self.check_code_explanations()
        self.check_model_constant()
        self.check_conclusion()

    def print_report(self) -> None:
        print(f"\n{'=' * 60}")
        print(f"Cookbook Audit Report: {self.notebook_path}")
        print(f"{'=' * 60}\n")

        if self.markdown_output and self.markdown_output.exists():
            print(f"📄 Markdown 审阅稿: {self.markdown_output}\n")

        if self.issues:
            print("CRITICAL ISSUES（必须修复）:")
            for issue in self.issues:
                print(f"  ❌ {issue}")
            print()

        if self.warnings:
            print("WARNINGS（建议优化）:")
            for warning in self.warnings:
                print(f"  ⚠️  {warning}")
            print()

        if not self.issues and not self.warnings:
            print("✅ 未发现自动化检查问题！请继续结合 style_guide.md 进行人工内容审阅。\n")

        print(f"{'=' * 60}")
        print(f"Summary: {len(self.issues)} critical issue(s), {len(self.warnings)} warning(s)")
        print(f"{'=' * 60}\n")

    def get_exit_code(self) -> int:
        return 1 if self.issues else 0


def main() -> int:
    if len(sys.argv) < 2:
        print(
            "用法: uv run python .agent/skills/cookbook-audit/validate_notebook.py <notebook.ipynb>"
        )
        return 1

    auditor = NotebookAuditor(sys.argv[1])
    auditor.convert_to_markdown()
    auditor.run_all_checks()
    auditor.print_report()
    return auditor.get_exit_code()


if __name__ == "__main__":
    sys.exit(main())
