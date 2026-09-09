from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from exam_intelligence.models import AnalysisReport, PatternMetadata, Question
from exam_intelligence.reporting.tables import markdown_table
from exam_intelligence.storage.project import Project


def render_markdown(
    report: AnalysisReport,
    questions: list[Question],
    patterns: list[PatternMetadata],
) -> str:
    lines = [
        "# Exam Intelligence Report",
        "",
        "> Historical frequency is not a prediction probability. Rankings are transparent study-priority heuristics.",
        "",
        "## Dataset",
        "",
        f"- {report.dataset['exam_variants']} exam variants",
        f"- {report.dataset['sittings']} sittings",
        f"- {report.dataset['subquestions']} subquestions",
        f"- Years: {', '.join(report.dataset['years']) if report.dataset['years'] else 'not supplied'}",
        "",
        "## Highest-frequency topics",
        "",
        markdown_table(
            ["Rank", "Topic", "Variants", "Sittings", "Subquestions"],
            [
                [index, item.key, f"{item.variant_count}/{item.total_variants} ({item.variant_rate:.1f}%)", f"{item.sitting_count}/{item.total_sittings} ({item.sitting_rate:.1f}%)", f"{item.question_count}/{item.total_questions}"]
                for index, item in enumerate(report.topic_frequencies, 1)
            ],
        ),
        "",
        "## Highest-value patterns",
        "",
    ]
    frequency_by_key = {item.key: item for item in report.pattern_frequencies}
    lines.append(
        markdown_table(
            ["Rank", "Pattern", "Historical", "Recent (5)", "Ease", "SOS", "ROI"],
            [
                [
                    index,
                    score.key,
                    f"{frequency_by_key[score.key].variant_count}/{frequency_by_key[score.key].total_variants} ({score.historical_frequency:.1f}%)",
                    f"{score.recent_frequency:.1f}%" if score.recent_frequency is not None else "unknown",
                    f"{score.ease:.0f}" if score.ease is not None else "unknown",
                    f"{score.sos_score:.1f}",
                    f"{score.study_roi:.1f}",
                ]
                for index, score in enumerate(report.scores, 1)
            ],
        )
    )
    lines.extend(["", "## Reused question structures", ""])
    if report.duplicates:
        by_id = {question.question_id: question for question in questions}
        for duplicate in report.duplicates[:20]:
            left = by_id.get(str(duplicate["left_question_id"]))
            right = by_id.get(str(duplicate["right_question_id"]))
            lines.append(
                f"- **{duplicate['pattern']}** — {left.question_id if left else duplicate['left_question_id']} ↔ "
                f"{right.question_id if right else duplicate['right_question_id']} "
                f"({duplicate['type']}, similarity {float(duplicate['similarity']):.2f})"
            )
    else:
        lines.append("No cross-exam reused structures were detected.")
    if report.plan:
        lines.extend(_plan_section(report.plan))
    lines.extend(_recipe_sections(report, questions, patterns))
    lines.extend(["", "## Limitations", "", "- Historical occurrence describes this dataset only; the next exam can differ.", "- Difficulty and learning-time estimates are heuristics.", "- Missing marks are kept unknown; coverage is shown as a range rather than fake precision.", ""])
    return "\n".join(lines)


def _plan_section(plan: object) -> list[str]:
    lines = [
        "",
        "## Minimum pass plan",
        "",
        f"Target: **{plan.target_grade:g}/{plan.max_grade:g}**  ",
        f"Safety coverage target: **{plan.safety_target:g}/{plan.max_grade:g}**  ",
        f"Estimated historical coverage: **{plan.estimated_coverage_low:g}–{plan.estimated_coverage_high:g}/{plan.max_grade:g}**",
        "",
    ]
    labels = {
        "must_know": "MUST KNOW",
        "backup_points": "BACKUP POINTS",
        "only_if_time": "ONLY IF TIME",
        "skip_for_now": "SKIP FOR NOW",
    }
    for category, label in labels.items():
        lines.extend([f"### {label}", ""])
        matches = [item for item in plan.items if item.category == category]
        if not matches:
            lines.append("- None.")
        for item in matches:
            lines.append(f"- **{item.pattern}** — ~{item.estimated_minutes} min. {'; '.join(item.rationale)}.")
        lines.append("")
    lines.extend([f"> {plan.warning}", ""])
    return lines


def _recipe_sections(report: AnalysisReport, questions: list[Question], patterns: list[PatternMetadata]) -> list[str]:
    metadata = {pattern.id: pattern for pattern in patterns}
    grouped: dict[str, list[Question]] = defaultdict(list)
    for question in questions:
        grouped[question.pattern].append(question)
    lines = ["", "## Pattern recipes", ""]
    for score in report.scores[:5]:
        pattern = metadata.get(score.key)
        if not pattern:
            continue
        lines.extend([f"### {pattern.name}", "", f"Canonical pattern: `{pattern.id}`", ""])
        if pattern.recognition:
            lines.extend([f"Recognize: `{pattern.recognition}`", ""])
        if pattern.preferred_methods:
            lines.extend([f"Method: {', '.join(pattern.preferred_methods)}", ""])
        if pattern.why_method_works:
            lines.extend([f"Why it works: {pattern.why_method_works}", ""])
        if pattern.multiple_solution_methods:
            lines.extend(
                [
                    "Supplied material contains multiple solution methods: "
                    + ", ".join(pattern.multiple_solution_methods),
                    "",
                ]
            )
        if pattern.recipe:
            if pattern.source == "built_in" and not pattern.solution_sources:
                lines.extend(
                    [
                        "Recipe source: inferred standard method; no supplied solved material was available.",
                        "",
                    ]
                )
            lines.extend([f"{index}. {step}" for index, step in enumerate(pattern.recipe, 1)])
            lines.append("")
        if pattern.common_traps:
            lines.append(f"Common trap: {pattern.common_traps[0]}")
            lines.append("")
        if pattern.solution_sources:
            lines.append("Course solution sources:")
            for source in pattern.solution_sources:
                pages = f" pages {', '.join(map(str, source.pages))}" if source.pages else ""
                lines.append(f"- {source.source_type}: {source.file}{pages}")
            lines.append("")
        difficulty_order = {
            "very_easy": 0,
            "easy": 1,
            "medium": 2,
            "hard": 3,
            "very_hard": 4,
            "unknown": 5,
        }
        members = sorted(
            grouped[score.key],
            key=lambda item: (difficulty_order[item.difficulty], item.marks or 0),
        )
        if members:
            representatives = [members[0], members[len(members) // 2], members[-1]]
            seen: set[str] = set()
            lines.append("Historical examples:")
            for question in representatives:
                if question.question_id in seen:
                    continue
                seen.add(question.question_id)
                page = f", page {question.source.page}" if question.source.page else ""
                lines.append(f"- {question.exam_id} {question.label} — `{question.raw_text}` ({question.source.file}{page})")
            lines.append("")
    return lines


def write_markdown_report(project: Project, report: AnalysisReport, destination: Path | None = None) -> Path:
    output = destination or project.state / "reports" / "report.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown(report, project.questions(), project.patterns()), encoding="utf-8")
    return output
