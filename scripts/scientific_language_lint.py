#!/usr/bin/env python3
"""Flag Chinese scientific-writing phrases that merit evidence-aware review.

A match is a review candidate, not a verdict that the wording is wrong. The
tool never rewrites the source file.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    pattern: str
    message: str
    question: str


@dataclass(frozen=True)
class Finding:
    line: int
    column: int
    match: str
    rule_id: str
    category: str
    severity: str
    message: str
    question: str


RULES: tuple[Rule, ...] = (
    Rule(
        "TREND_WITHOUT_GATE",
        "统计证据",
        "REVIEW",
        r"呈(?:现)?[^，。；\n]{0,16}趋势|趋势性",
        "“趋势”不是独立统计结论，需核对预设阈值、效应量和区间。",
        "是否有预先定义的趋势标准，或应直接报告效应量与置信区间？",
    ),
    Rule(
        "RESTORATION_STRONG",
        "恢复性主张",
        "HIGH",
        r"恢复正常|恢复至正常|完全恢复|正常化|逆转(?:了)?",
        "该表达可能暗示达到参照水平或因果性恢复。",
        "终点是否达到预设参照范围，并有组间统计支持？",
    ),
    Rule(
        "CAUSAL_VERB",
        "因果强度",
        "HIGH",
        r"驱动|介导|决定|必要(?:条件)?|充分(?:条件)?",
        "强因果动词需与干预、时间顺序、中介或必要/充分性实验相匹配。",
        "研究设计具体支持关联、优先节点、干预效应、中介还是必要/充分性？",
    ),
    Rule(
        "VAGUE_COUPLING",
        "指代与抽象化",
        "REVIEW",
        r"该耦联|这一耦联|上述耦联|该闭环|这一闭环",
        "抽象指代可能使大同行无法迅速识别两个被连接的对象。",
        "能否直接写出细胞、通路、分子或表型两端？",
    ),
    Rule(
        "METAPHORIC_MECHANISM",
        "机制隐喻",
        "REVIEW",
        r"关键载体|承载者|稳态上限|方向回归|参照方向|机制闭环",
        "该搭配可能带有自造感或隐含未测量的机制过程。",
        "它是领域惯用表达、本研究定义，还是可改为实际测量指标？",
    ),
    Rule(
        "STATE_REGRESSION",
        "指标—表述错配",
        "HIGH",
        r"(?:细胞)?状态[^，。；\n]{0,12}(?:回归|恢复|逆转|正常化)",
        "“状态回归/恢复”可能混淆状态比例、表达谱距离和轨迹位置。",
        "实际测量的是状态占比、转录表征、程序评分还是轨迹坐标？",
    ),
    Rule(
        "EMBEDDING_AS_BIOLOGY",
        "计算量—生物学错配",
        "HIGH",
        r"细胞表征[^，。；\n]{0,12}(?:向|朝)[^，。；\n]{0,12}状态(?:移动|迁移|转变)",
        "模型表征空间中的移动不等同于真实细胞状态转变。",
        "能否明确写为嵌入距离、相似度或分类概率的变化？",
    ),
    Rule(
        "MODIFIER_STACK",
        "中文自然度",
        "REVIEW",
        r"同龄非转基因对照小鼠",
        "连续定语较密，虽可理解，但可能不如按研究设计拆开自然。",
        "是否可写为“同龄野生型对照”或先定义对照组后简称？",
    ),
    Rule(
        "TRANSLATIONESE_REFERENCE",
        "疑似硬译或自造搭配",
        "REVIEW",
        r"非转基因参照|回到对照方向|向对照方向回归|向参照方向回归",
        "该搭配不像稳定的中文专业术语，建议联网核验惯用说法。",
        "原始指标究竟显示趋近、相似度提高、差异缩小还是比例改变？",
    ),
    Rule(
        "EVIDENCE_HEAVY_ADJECTIVE",
        "证据强词",
        "REVIEW",
        r"稳定重塑|一致预测|保守机制|首次发现|首次揭示|首个|关键机制|核心机制",
        "强限定词需要预设判据、独立证据或系统检索支持。",
        "文中是否展示了重复性、跨物种一致性、优先性或新颖性依据？",
    ),
    Rule(
        "DISEASE_MODEL_SHORTCUT",
        "模型命名",
        "REVIEW",
        r"阿尔茨海默病小鼠|抑郁症小鼠|认知障碍小鼠",
        "模型动物不宜无条件等同于人类疾病实体。",
        "是否应写明具体模型、建模方式及对应表型？",
    ),
    Rule(
        "ENRICHMENT_ENTITY",
        "分析对象",
        "REVIEW",
        r"富集(?:了|出|到)?[^，。；\n]{0,10}(?:分子|蛋白|基因)",
        "富集分析通常支持功能条目、通路或基因集富集，不等同于分子本身富集。",
        "实际结果是通路富集、基因集过度代表，还是表达量升高？",
    ),
)


def lint_text(text: str, rules: Sequence[Rule] = RULES) -> list[Finding]:
    """Return de-duplicated findings in source order."""
    findings: list[Finding] = []
    seen: set[tuple[int, int, str, str]] = set()
    for line_number, line in enumerate(text.splitlines(), start=1):
        for rule in rules:
            for match in re.finditer(rule.pattern, line):
                key = (line_number, match.start() + 1, match.group(0), rule.rule_id)
                if key in seen:
                    continue
                seen.add(key)
                findings.append(
                    Finding(
                        line=line_number,
                        column=match.start() + 1,
                        match=match.group(0),
                        rule_id=rule.rule_id,
                        category=rule.category,
                        severity=rule.severity,
                        message=rule.message,
                        question=rule.question,
                    )
                )
    return sorted(findings, key=lambda item: (item.line, item.column, item.rule_id))


def read_source(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8")


def render_text(findings: Iterable[Finding]) -> str:
    rows = list(findings)
    if not rows:
        return "未发现词表型风险；这不等于已完成事实、统计或术语来源核验。"
    output = [f"发现 {len(rows)} 个需人工复核的表达（命中不等于错误）："]
    for item in rows:
        output.extend(
            [
                f"- L{item.line}:C{item.column} [{item.severity}] {item.category} / {item.rule_id}",
                f"  命中：{item.match}",
                f"  提示：{item.message}",
                f"  核对：{item.question}",
            ]
        )
    return "\n".join(output)


def run_self_test() -> None:
    sample = """运动使同龄非转基因对照小鼠的该状态向非转基因参照方向回归。
该变化呈部分恢复趋势，并驱动该耦联。
细胞表征向运动相关状态移动。
我们检测了少突胶质细胞状态比例和程序评分。
"""
    findings = lint_text(sample)
    found_rules = {item.rule_id for item in findings}
    expected = {
        "MODIFIER_STACK",
        "TRANSLATIONESE_REFERENCE",
        "STATE_REGRESSION",
        "TREND_WITHOUT_GATE",
        "CAUSAL_VERB",
        "VAGUE_COUPLING",
        "EMBEDDING_AS_BIOLOGY",
    }
    missing = sorted(expected - found_rules)
    if missing:
        raise AssertionError(f"missing expected rules: {missing}")
    keys = [(f.line, f.column, f.match, f.rule_id) for f in findings]
    if len(keys) != len(set(keys)):
        raise AssertionError("duplicate findings detected")
    print(f"SELF_TEST_PASS: {len(findings)} findings; expected rules present")


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Flag Chinese scientific wording that merits evidence-aware review."
    )
    parser.add_argument("source", nargs="?", help="UTF-8 text/Markdown path, or - for stdin")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if not args.self_test and not args.source:
        parser.error("source is required unless --self-test is used")
    return args


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    if args.self_test:
        run_self_test()
        return 0
    try:
        findings = lint_text(read_source(args.source))
    except (OSError, UnicodeError) as exc:
        print(f"读取失败：{exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps([asdict(item) for item in findings], ensure_ascii=False, indent=2))
    else:
        print(render_text(findings))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
