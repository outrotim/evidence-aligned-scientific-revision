# Evidence-Aligned Scientific Revision

A reusable AI-agent skill for auditing and revising Chinese or English scientific writing while keeping claims aligned with the underlying evidence.

一个可共享的 AI agent skill，用于核验中英文科研表达的术语来源、证据强度、因果边界和学术自然度。

## What it does

- Distinguishes standard terminology from mainstream phrasing, reasonable combinations, project-specific operational labels, translationese, and evidence mismatch.
- Maps statistical, single-cell, network, machine-learning, virtual-perturbation, wet-lab, and causal evidence to appropriate scientific wording.
- Preserves strong positive storytelling without turning model predictions into experimental facts.
- Audits terminology and claim consistency across titles, abstracts, Results, Discussion, figure legends, grants, and reviewer responses.
- Includes a lightweight Chinese scientific-language linter that flags phrases for human review without rewriting the source.

## 核心能力

- 将术语与表达分为 A–F 六级：
  - `A` 规范术语
  - `B` 主流学术搭配
  - `C` 合理组合表达
  - `D` 本研究操作性命名
  - `E` 英文硬译或自造感明显
  - `F` 证据或指标错配
- 区分“可以这样写”与“这是公认术语”。
- 区分描述、相关、网络推断、基础模型表征、虚拟扰动、体外干预、体内干预与正式因果估计。
- 当用户询问“是否规范、主流或自造”时，要求优先查证正式术语资源、学会指南和原始文献。

## Repository structure

```text
.
├── SKILL.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── evidence-language-ladder.md
│   ├── metric-wording-map.md
│   └── terminology-provenance.md
└── scripts/
    └── scientific_language_lint.py
```

## Installation

### Codex

```bash
git clone https://github.com/outrotim/evidence-aligned-scientific-revision.git
mkdir -p ~/.codex/skills
cp -R evidence-aligned-scientific-revision ~/.codex/skills/
```

### Other agent skill directories

Copy the repository into the skill directory used by your agent runtime, for example:

```bash
mkdir -p ~/.agents/skills
cp -R evidence-aligned-scientific-revision ~/.agents/skills/
```

## Usage

Invoke the skill explicitly:

```text
Use $evidence-aligned-scientific-revision to determine whether this phrase is
standard terminology, mainstream academic wording, an operational label, or
mismatched to the evidence: "..."
```

中文示例：

```text
请使用 $evidence-aligned-scientific-revision 审查下列表达，判断它是规范术语、
主流搭配、合理组合、本研究操作性命名，还是证据错配：“……”
```

## Language linter

The linter identifies wording that merits evidence-aware human review. A match is not an automatic verdict.

```bash
python3 scripts/scientific_language_lint.py manuscript.md
python3 scripts/scientific_language_lint.py manuscript.md --format json
python3 scripts/scientific_language_lint.py --self-test
```

## Design principles

1. Verify the metric before revising the sentence.
2. Do not equate grammatical plausibility with accepted terminology.
3. Preserve the identity of each evidence type.
4. Use the strongest wording that the evidence genuinely supports.
5. Allow original concepts, but mark them as operational definitions or working models.
6. Re-check prior AI suggestions from first principles instead of defending them.

## Scope and limitations

This skill supports scientific writing review. It does not replace domain experts, statisticians, reporting guidelines, research-integrity review, or journal-specific editorial decisions. Internet searches should use authoritative primary sources and should not upload confidential manuscripts.

## License

[MIT License](LICENSE)

