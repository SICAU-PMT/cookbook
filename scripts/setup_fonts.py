#!/usr/bin/env python3
"""
将源 WOFF2/TTF/OTF 字体切分为按 unicode-range 按需加载的 WOFF2 分片，
并生成 web/public/fonts/fonts.css。
"""

from __future__ import annotations

import argparse
import io
import os
import tempfile
import urllib.request
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

DEFAULT_REGULAR_SOURCE = os.environ.get("PMT_FONT_REGULAR", "")
DEFAULT_BOLD_SOURCE = os.environ.get("PMT_FONT_BOLD", "")

# 基础拉丁、希腊、西里尔与常用标点区间（作为首屏优先加载分片）
LATIN_EXT_RANGES: list[tuple[int, int]] = [
    (0x0000, 0x052F),
    (0x1E00, 0x27BF),
    (0x2C60, 0x2C7F),
    (0xFB00, 0xFB06),  # 连字 fi, fl 等
]

# CJK 标点、全角符号与常用符号
CJK_PUNCT_RANGES: list[tuple[int, int]] = [
    (0x2E80, 0x303F),
    (0x3100, 0x31FF),
    (0xFE10, 0xFE6F),
    (0xFF00, 0xFFEF),
]

# 常见简体中文高频字（按常见度拆入第一批 CJK 分片，减少首屏网络往返）
COMMON_HANZI_SAMPLE = (
    "的一是在不了有和人这中大为上个国我以要他时来用们生到作地于出就分对成会可主发年动同工也能下过子说产种面而方后多定行学法所民得经十三之进着等部度家电力里如水化高自二理起小物现实加量都两体制机当使点从业本去把性好应开它合还因由其些然前外天政四日那社义事平形相全表间样与关各重新线内数正心反你明看原又么利比或但质气第向道命此变条只没结解问意建月公无系军很情者最立代想已通并提直题党程展五果料象员革位入常文总次品式活设及管特件长求老头基资边流路级少图山统接知较将组见计别她手角期根论运农指几九区强放决西被干做必战先回则任取据处队南给色光门即保治北造百规热领七海口东导器压志世金增争济阶油思术极交受联什认六共权收证改清己美再采转更单风切打白教速花带安场身车例真务具万每目至达走积示议声报斗完类八离华名确才科张信马节话米整空元况今集温传土许步群广石记需段研界拉林律叫且究观越织装影算低持音众书布复容儿须际商非验连断深难近矿千周委素技备半办青省列习响约支般史感劳便团往酸历市克何除消构府称太准精值号率族维划选标写存候毛亲快效斯院查江型眼王按格养易置派层片始却专状育厂京识适属圆包火住调满县局照参红细引听该铁价严"
    "博客教程指南实践文档模型智能体提示词检索增强微调评测观察工具调用工作流代码笔记数据科学机器学习深度学习神经网络向量数据库嵌入上下文压缩多模态视觉理解结构化输出函数参数校验环境配置安装部署运行示例报错修复贡献投稿审核索引作者清单川农普罗米修斯实验室开源社区"
)


def download_bytes(url: str) -> bytes:
    print(f"下载: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "SICAU-PMT-Cookbook-FontSetup"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def load_font_bytes(source: str) -> bytes:
    if source.startswith(("http://", "https://")):
        return download_bytes(source)
    return Path(source).read_bytes()


def ranges_to_css(codepoints: list[int]) -> str:
    """将排序后的码位列表压缩为 CSS unicode-range 字符串。"""
    if not codepoints:
        return ""
    cps = sorted(set(codepoints))
    ranges: list[str] = []
    start = prev = cps[0]
    for cp in cps[1:]:
        if cp == prev + 1:
            prev = cp
        else:
            ranges.append(f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}")
            start = prev = cp
    ranges.append(f"U+{start:X}" if start == prev else f"U+{start:X}-{prev:X}")
    return ", ".join(ranges)


def in_ranges(cp: int, ranges: list[tuple[int, int]]) -> bool:
    return any(lo <= cp <= hi for lo, hi in ranges)


def build_slices(
    font_bytes: bytes,
    variant_name: str,
    weight: str,
    slices_dir: Path,
    include_latin: bool = True,
) -> list[str]:
    """按 unicode-range 切分字体为 WOFF2 并返回 CSS @font-face 规则列表。"""
    base_font = TTFont(io.BytesIO(font_bytes))
    cmap = base_font.getBestCmap() or {}
    all_cps = sorted(cmap.keys())
    base_font.close()

    latin_cps = [cp for cp in all_cps if in_ranges(cp, LATIN_EXT_RANGES)]
    punct_cps = [cp for cp in all_cps if in_ranges(cp, CJK_PUNCT_RANGES)]
    used_set = set(latin_cps) | set(punct_cps)

    common_hanzi_cps = sorted(
        {ord(ch) for ch in COMMON_HANZI_SAMPLE if ord(ch) in cmap and ord(ch) not in used_set}
    )
    used_set.update(common_hanzi_cps)

    remaining_cps = [cp for cp in all_cps if cp not in used_set]

    groups: list[tuple[str, list[int]]] = [
        ("cjk-punct", punct_cps),
        ("cjk-common", common_hanzi_cps),
    ]
    if include_latin:
        groups.insert(0, ("latin", latin_cps))

    chunk_size = 2400
    for idx in range(0, len(remaining_cps), chunk_size):
        chunk = remaining_cps[idx : idx + chunk_size]
        groups.append((f"cjk-{idx // chunk_size:02d}", chunk))

    css_rules: list[str] = []
    with tempfile.NamedTemporaryFile(suffix=".woff2") as tmp_src:
        tmp_src.write(font_bytes)
        tmp_src.flush()

        for group_name, cps in groups:
            if not cps:
                continue
            font = TTFont(tmp_src.name)
            options = Options()
            options.flavor = "woff2"
            options.layout_features = ["*"]
            options.hinting = False
            options.desubroutinize = False

            subsetter = Subsetter(options=options)
            subsetter.populate(unicodes=cps)
            subsetter.subset(font)

            out_name = f"{variant_name}-{group_name}.woff2"
            out_path = slices_dir / out_name
            font.save(out_path)
            font.close()

            urange = ranges_to_css(cps)
            css_rules.append(
                "\n".join(
                    [
                        "@font-face {",
                        '  font-family: "PMT Serif CJK";',
                        f'  src: url("./slices/{out_name}") format("woff2");',
                        f"  font-weight: {weight};",
                        "  font-style: normal;",
                        "  font-display: swap;",
                        '  font-feature-settings: "kern" 1, "liga" 1;',
                        f"  unicode-range: {urange};",
                        "}",
                    ]
                )
            )

    print(f"  ✓ {variant_name} 已生成 {len(css_rules)} 个 WOFF2 分片")
    return css_rules


def main() -> None:
    parser = argparse.ArgumentParser(description="构建 PMT Serif CJK unicode-range WOFF2 分片")
    parser.add_argument(
        "--regular", default=DEFAULT_REGULAR_SOURCE, help="Regular 字重源路径或 URL"
    )
    parser.add_argument("--bold", default=DEFAULT_BOLD_SOURCE, help="Bold CJK 字重源路径或 URL")
    args = parser.parse_args()

    sources = [
        ("regular", args.regular, "400", True),
        ("bold", args.bold, "600 800", False),
    ]
    missing = [name for name, src, _, _ in sources if not src]
    if missing:
        raise SystemExit(
            f"请通过 --regular / --bold 或环境变量 PMT_FONT_REGULAR / PMT_FONT_BOLD 指定源字体 ({', '.join(missing)})"
        )

    repo_root = Path(__file__).resolve().parent.parent
    fonts_dir = repo_root / "web" / "public" / "fonts"
    slices_dir = fonts_dir / "slices"
    slices_dir.mkdir(parents=True, exist_ok=True)

    # 清理旧分片
    for old_file in slices_dir.glob("*.woff2"):
        old_file.unlink()

    all_rules: list[str] = [
        "/* Generated by scripts/setup_fonts.py — PMT Serif CJK unicode-range slices */",
        "/* Uses unicode-range slicing so browsers only fetch characters present on the page. */",
        "",
    ]

    for variant_name, src, weight, include_latin in sources:
        raw_bytes = load_font_bytes(src)
        rules = build_slices(
            font_bytes=raw_bytes,
            variant_name=variant_name,
            weight=weight,
            slices_dir=slices_dir,
            include_latin=include_latin,
        )
        all_rules.extend(rules)
        all_rules.append("")

    (fonts_dir / "fonts.css").write_text("\n".join(all_rules), encoding="utf-8")
    print(f"✅ 已生成 {fonts_dir / 'fonts.css'}")


if __name__ == "__main__":
    main()
