from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from exam_intelligence.analysis.pipeline import analyze_project
from exam_intelligence.analysis.taxonomy import known_pattern_ids
from exam_intelligence.extraction.loader import add_sources
from exam_intelligence.models import Exam, PatternMetadata, Question
from exam_intelligence.reporting import write_json_report, write_markdown_report
from exam_intelligence.storage.cache import sha256_file
from exam_intelligence.storage.project import Project, ProjectError, find_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="exam-intelligence",
        description="Local historical exam analytics and target-grade study planning.",
    )
    parser.add_argument("--project", type=Path, help="Project root (defaults to current/parent project).")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Initialize local project state.")
    init.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    init.add_argument("--force", action="store_true", help="Recreate state files (destructive).")

    add = subparsers.add_parser("add", help="Hash and cache source files without blind OCR.")
    add.add_argument("path", type=Path)
    add.add_argument("--type", required=True, choices=["exam", "solution", "notes", "book", "other"])

    import_data = subparsers.add_parser("import-data", help="Import agent-classified exams/questions JSON.")
    import_data.add_argument("path", type=Path)

    subparsers.add_parser("analyze", help="Rebuild deterministic statistics and ranking.")
    subparsers.add_parser("stats", help="Show historical occurrence statistics.")
    subparsers.add_parser("patterns", help="List canonical pattern metadata and occurrences.")

    report = subparsers.add_parser("report", help="Write Markdown and JSON reports.")
    report.add_argument("--output", type=Path, help="Markdown destination; JSON uses the same stem.")

    for name, help_text in [("plan", "Build a safety-margin target-grade plan."), ("cram", "Build a short tactical plan.")]:
        command = subparsers.add_parser(name, help=help_text)
        command.add_argument("--target", required=True, type=float)
        command.add_argument("--hours", type=float)

    practice = subparsers.add_parser("practice", help="Generate clearly labelled new practice questions.")
    practice.add_argument("--top", type=int, default=5)
    practice.add_argument("--difficulty", choices=["easy", "exam-like", "harder"], default="exam-like")

    explain = subparsers.add_parser("explain", help="Explain one canonical pattern.")
    explain.add_argument("pattern")

    compare = subparsers.add_parser("compare", help="Compare exams selected by ID/date substring.")
    compare.add_argument("left")
    compare.add_argument("right")

    review = subparsers.add_parser("review", help="Show low-confidence classifications.")
    review.add_argument("--threshold", type=float, default=0.70)

    correction = subparsers.add_parser("set-pattern", help="Persist a manual pattern correction.")
    correction.add_argument("question_id")
    correction.add_argument("pattern")
    correction.add_argument("--topic")
    correction.add_argument("--allow-new", action="store_true")

    profile = subparsers.add_parser("profile", help="Update or show course-specific mastery.")
    profile.add_argument("--target", type=float)
    profile.add_argument("--hours", type=float)
    profile.add_argument("--mastery", action="append", default=[], metavar="TOPIC=0..1")
    profile.add_argument("--inferred", action="store_true", help="Mark supplied mastery values as inferred.")

    subparsers.add_parser("rebuild", help="Rebuild statistics from validated records.")
    subparsers.add_parser("doctor", help="Validate state, references, taxonomy, and cache hashes.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            return command_init(args)
        project = Project(args.project) if args.project else find_project()
        project.require()
        handler = globals()[f"command_{args.command.replace('-', '_')}"]
        return int(handler(project, args) or 0)
    except (ProjectError, ValidationError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


def command_init(args: argparse.Namespace) -> int:
    project = Project(args.path)
    created = project.initialize(force=args.force)
    print(f"Initialized exam-intelligence project at {project.state}" if created else f"Project already exists at {project.state}")
    return 0


def command_add(project: Project, args: argparse.Namespace) -> int:
    result = add_sources(project, args.path, args.type)
    print(f"{result.new} new source(s) detected")
    print(f"{result.cached} cached source(s) reused")
    print(f"{result.changed} changed source(s) reprocessed")
    if result.needs_review:
        print(f"{result.needs_review} source(s) need visual/extraction review")
    for error in result.errors or []:
        print(f"warning: {error}", file=sys.stderr)
    if args.path.is_file():
        json_files = [args.path] if args.path.suffix.lower() == ".json" else []
    else:
        json_files = list(args.path.rglob("*.json"))
    imported = 0
    for path in json_files:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and ("exams" in payload or "questions" in payload):
                imported += _import_payload(project, payload)[0]
        except (json.JSONDecodeError, ValidationError):
            continue
    if imported:
        print(f"{imported} classified record(s) imported from structured JSON")
    return 0


def command_import_data(project: Project, args: argparse.Namespace) -> int:
    payload = json.loads(args.path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Structured data must be an object containing 'exams' and/or 'questions'.")
    count, details = _import_payload(project, payload)
    print(f"Imported {count} classified record(s): {details}")
    return 0


def _import_payload(project: Project, payload: dict[str, Any]) -> tuple[int, str]:
    exams = [Exam.model_validate(value) for value in payload.get("exams", [])]
    questions = [Question.model_validate(value) for value in payload.get("questions", [])]
    patterns = [PatternMetadata.model_validate(value) for value in payload.get("patterns", [])]
    exam_added, exam_updated = project.upsert_exams(exams)
    question_added, question_updated = project.upsert_questions(questions, preserve_manual=True)
    if patterns:
        existing = {item.id: item for item in project.patterns()}
        existing.update({item.id: item for item in patterns})
        project.save_models("patterns.json", sorted(existing.values(), key=lambda item: item.id))
    total = len(exams) + len(questions) + len(patterns)
    details = f"exams +{exam_added}/~{exam_updated}, questions +{question_added}/~{question_updated}, patterns {len(patterns)}"
    return total, details


def command_analyze(project: Project, _args: argparse.Namespace) -> int:
    report = analyze_project(project)
    _print_summary(report)
    return 0


def command_rebuild(project: Project, args: argparse.Namespace) -> int:
    return command_analyze(project, args)


def command_stats(project: Project, _args: argparse.Namespace) -> int:
    report = analyze_project(project)
    print("Topics (historical occurrence, not prediction probability):")
    for item in report.topic_frequencies:
        print(f"  {item.key}: {item.variant_count}/{item.total_variants} variants ({item.variant_rate:.1f}%), {item.question_count} subquestions")
    print("Patterns:")
    for item in report.pattern_frequencies:
        print(f"  {item.key}: {item.variant_count}/{item.total_variants} variants ({item.variant_rate:.1f}%), {item.sitting_count}/{item.total_sittings} sittings")
    return 0


def command_patterns(project: Project, _args: argparse.Namespace) -> int:
    report = analyze_project(project)
    frequencies = {item.key: item for item in report.pattern_frequencies}
    for pattern in project.patterns():
        frequency = frequencies.get(pattern.id)
        occurrence = f"{frequency.variant_count}/{frequency.total_variants} variants" if frequency else "no classified occurrences"
        print(f"{pattern.id}\n  {pattern.name} — {occurrence}")
    return 0


def command_report(project: Project, args: argparse.Namespace) -> int:
    report = analyze_project(project)
    markdown_path = args.output.resolve() if args.output else None
    json_path = markdown_path.with_suffix(".json") if markdown_path else None
    written_markdown = write_markdown_report(project, report, markdown_path)
    written_json = write_json_report(project, report, json_path)
    print(f"Wrote {written_markdown}")
    print(f"Wrote {written_json}")
    return 0


def command_plan(project: Project, args: argparse.Namespace) -> int:
    report = analyze_project(project, target=args.target, hours=args.hours)
    if report.plan is None:
        raise ValueError("A plan needs at least one exam and classified question.")
    _print_plan(report.plan, cram=False)
    return 0


def command_cram(project: Project, args: argparse.Namespace) -> int:
    if args.hours is None:
        raise ValueError("cram requires --hours.")
    report = analyze_project(project, target=args.target, hours=args.hours)
    if report.plan is None:
        raise ValueError("A cram plan needs at least one exam and classified question.")
    _print_plan(report.plan, cram=True)
    return 0


def _print_plan(plan: Any, *, cram: bool) -> None:
    if cram:
        print(f"YOU HAVE: {plan.available_hours:g} HOURS")
        print(f"TARGET: {plan.target_grade:g}/{plan.max_grade:g}")
        print(
            "HISTORICAL COVERAGE: "
            f"{plan.estimated_coverage_low:g}–{plan.estimated_coverage_high:g}/"
            f"{plan.max_grade:g}"
        )
        groups = [
            (("must_know",), "DO FIRST"),
            (("backup_points",), "BACKUP"),
            (("only_if_time", "skip_for_now"), "SKIP TONIGHT"),
        ]
    else:
        print(f"Target: {plan.target_grade:g}/{plan.max_grade:g}; safety target: {plan.safety_target:g}/{plan.max_grade:g}")
        print(f"Estimated historical coverage: {plan.estimated_coverage_low:g}–{plan.estimated_coverage_high:g}/{plan.max_grade:g}")
        groups = [
            (("must_know",), "MUST KNOW"),
            (("backup_points",), "BACKUP POINTS"),
            (("only_if_time",), "ONLY IF TIME"),
            (("skip_for_now",), "SKIP FOR NOW"),
        ]
    for categories, label in groups:
        matches = [item for item in plan.items if item.category in categories]
        if not matches:
            continue
        print(f"\n{label}")
        for index, item in enumerate(matches, 1):
            print(f"{index}. {item.pattern} — {item.estimated_minutes} min; ROI {item.study_roi:.0f}")
    print(f"\n{plan.warning}")


def command_practice(project: Project, args: argparse.Namespace) -> int:
    report = analyze_project(project)
    metadata = {item.id: item for item in project.patterns()}
    blocks = ["# Generated Practice", "", "Every item below is a **Generated practice question**, not a historical exam question.", ""]
    for index, score in enumerate(report.scores[: max(0, args.top)], 1):
        pattern = metadata.get(score.key)
        if not pattern or pattern.id == "unknown":
            continue
        question, solution = _generated_practice(pattern, index, args.difficulty)
        blocks.extend([
            f"## Generated practice question {index}", "", f"Pattern: `{pattern.id}`  ", f"Difficulty: {args.difficulty}", "", question, "", "<details>", "<summary>Solution</summary>", "", solution, "", "</details>", "",
        ])
    output = project.state / "reports" / "practice.md"
    output.write_text("\n".join(blocks), encoding="utf-8")
    print(f"Wrote {output}")
    return 0


def _generated_practice(pattern: PatternMetadata, index: int, difficulty: str) -> tuple[str, str]:
    bump = {"easy": 0, "exam-like": 2, "harder": 4}[difficulty]
    if pattern.id == "series.polynomial_over_exponential.ratio_test":
        power, base = index + 1 + bump, 2 + index
        return f"Determine whether $\\sum_{{n=1}}^\\infty n^{power}/{base}^n$ converges.", f"Use the ratio test. The limiting ratio is $1/{base}<1$, so the series converges absolutely."
    if pattern.id == "series.telescoping.partial_fractions":
        shift = index + bump
        return f"Find the sum of $\\sum_{{n=1}}^\\infty 1/[(n+{shift})(n+{shift + 1})]$.", f"Decompose as $1/(n+{shift})-1/(n+{shift + 1})$. Partial sums telescope; the sum is $1/{shift + 1}$."
    if pattern.id == "integral.basic_power":
        exponent = index + 2 + bump
        return f"Evaluate $\\int (3x^{exponent}-2x)\\,dx$.", f"Apply the power rule term by term: $3x^{exponent + 1}/{exponent + 1}-x^2+C$."
    if pattern.id == "integral.rewrite_roots_as_powers":
        root = 2 if difficulty == "easy" else 3
        return f"Evaluate $\\int (x^{{1/{root}}}+2/\\sqrt{{x}})\\,dx$.", "Rewrite every root as a rational power and apply the power rule term by term."
    if pattern.id == "derivative.implicit":
        power = 2 + bump // 2
        return f"For $x^{power}+y^{power}=4$, find $dy/dx$.", f"Differentiate both sides: ${power}x^{power - 1}+{power}y^{power - 1}y'=0$, then isolate $y'$."
    if pattern.id == "maclaurin.known_expansion":
        return "Find the Maclaurin polynomial through degree 4 for $e^x\\cos x$.", "Multiply the known Maclaurin series for $e^x$ and $\\cos x$, retaining only terms through degree 4."
    if pattern.id == "taylor.derivatives":
        return "Find the degree-3 Taylor polynomial for $\\log x$ centered at $x=1$.", "Compute derivatives through order 3 at 1 and substitute them into the Taylor formula."
    if pattern.id == "sequences.log_rational_same_degree":
        return f"Find $\\lim_{{n\\to\\infty}}\\log((3n+{index})/(5n+{index + 2}))$.", "Divide numerator and denominator by n, take the rational limit $3/5$, then use continuity of log."
    if pattern.id == "integral.improper.infinity":
        power = max(2, index + bump)
        return f"Determine whether $\\int_1^\\infty x^{{-{power}}}\\,dx$ converges and evaluate it.", f"Replace infinity by b, integrate, and take $b\\to\\infty$. For power {power}>1 the value is $1/{power - 1}$."
    if pattern.id == "power_series.interval":
        return "Find the radius and interval of convergence of $\\sum_{n=1}^\\infty x^n/n$.", "The ratio/root test gives radius 1. Check x=1 and x=-1 separately; only the alternating endpoint converges."
    recognition = pattern.recognition or pattern.name
    recipe = " ".join(f"{number}. {step}" for number, step in enumerate(pattern.recipe, 1))
    return f"Create and solve a fresh `{recognition}` problem using the canonical method for `{pattern.id}`.", recipe or f"Use: {', '.join(pattern.preferred_methods) or 'the course-approved method'}, and justify each step."


def command_explain(project: Project, args: argparse.Namespace) -> int:
    pattern = next((item for item in project.patterns() if item.id == args.pattern), None)
    if not pattern:
        raise ValueError(f"Unknown pattern: {args.pattern}")
    questions = [item for item in project.questions() if item.pattern == pattern.id]
    print(pattern.name)
    print(f"Canonical pattern: {pattern.id}")
    if pattern.recognition:
        print(f"Recognition: {pattern.recognition}")
    if pattern.preferred_methods:
        print(f"Method: {', '.join(pattern.preferred_methods)}")
    if pattern.why_method_works:
        print(f"Why it works: {pattern.why_method_works}")
    if pattern.multiple_solution_methods:
        print(f"Alternative supplied methods: {', '.join(pattern.multiple_solution_methods)}")
    if pattern.recipe:
        print("Recipe:")
        for index, step in enumerate(pattern.recipe, 1):
            print(f"  {index}. {step}")
    if pattern.common_traps:
        print(f"Common mistakes: {'; '.join(pattern.common_traps)}")
    if pattern.solution_sources:
        print("Course solution sources:")
        for source in pattern.solution_sources:
            pages = f" pages {', '.join(map(str, source.pages))}" if source.pages else ""
            print(f"  {source.source_type}: {source.file}{pages}")
    if questions:
        print("Historical examples:")
        for question in questions:
            print(f"  {question.exam_id} {question.label}: {question.raw_text} [{question.source.file}{':' + str(question.source.page) if question.source.page else ''}]")
    return 0


def command_compare(project: Project, args: argparse.Namespace) -> int:
    exams = project.exams()
    questions = project.questions()
    left_ids = {exam.exam_id for exam in exams if args.left in exam.exam_id or (exam.date and args.left in exam.date)}
    right_ids = {exam.exam_id for exam in exams if args.right in exam.exam_id or (exam.date and args.right in exam.date)}
    if not left_ids or not right_ids:
        raise ValueError("Each selector must match at least one exam ID or date.")
    left_patterns = {question.pattern for question in questions if question.exam_id in left_ids}
    right_patterns = {question.pattern for question in questions if question.exam_id in right_ids}
    left_topics = {question.topic for question in questions if question.exam_id in left_ids}
    right_topics = {question.topic for question in questions if question.exam_id in right_ids}
    print(f"Repeated topics: {', '.join(sorted(left_topics & right_topics)) or 'none'}")
    print(f"New topics in {args.right}: {', '.join(sorted(right_topics - left_topics)) or 'none'}")
    print(f"Disappeared topics since {args.left}: {', '.join(sorted(left_topics - right_topics)) or 'none'}")
    print(f"Repeated patterns: {', '.join(sorted(left_patterns & right_patterns)) or 'none'}")
    print(f"New in {args.right}: {', '.join(sorted(right_patterns - left_patterns)) or 'none'}")
    print(f"Disappeared since {args.left}: {', '.join(sorted(left_patterns - right_patterns)) or 'none'}")
    report = analyze_project(project)
    cross = [item for item in report.duplicates if _cross_match(item, questions, left_ids, right_ids)]
    print("Near-exact/structural reuse:")
    for item in cross:
        print(f"  {item['left_question_id']} ↔ {item['right_question_id']} ({item['type']}, {float(item['similarity']):.2f})")
    if not cross:
        print("  none")
    return 0


def _cross_match(item: dict[str, object], questions: list[Question], left_ids: set[str], right_ids: set[str]) -> bool:
    exam_by_question = {question.question_id: question.exam_id for question in questions}
    left_exam = exam_by_question.get(str(item["left_question_id"]))
    right_exam = exam_by_question.get(str(item["right_question_id"]))
    return bool((left_exam in left_ids and right_exam in right_ids) or (left_exam in right_ids and right_exam in left_ids))


def command_review(project: Project, args: argparse.Namespace) -> int:
    uncertain = [question for question in project.questions() if question.confidence < args.threshold]
    for question in sorted(uncertain, key=lambda item: item.confidence):
        possible = f"; possible: {', '.join(question.possible_patterns)}" if question.possible_patterns else ""
        print(f"[{question.confidence:.2f}] {question.exam_id} {question.label} ({question.question_id})\n  predicted: {question.pattern}{possible}\n  {question.raw_text}")
    print(f"{len(uncertain)} classification(s) below {args.threshold:.2f}")
    return 1 if uncertain else 0


def command_set_pattern(project: Project, args: argparse.Namespace) -> int:
    questions = project.questions()
    question = next((item for item in questions if item.question_id == args.question_id), None)
    if question is None:
        raise ValueError(f"Unknown question ID: {args.question_id}")
    if args.pattern not in known_pattern_ids(project.patterns()) and not args.allow_new:
        raise ValueError("Unknown pattern. Add it to patterns.json or repeat with --allow-new.")
    if args.allow_new and args.pattern not in known_pattern_ids(project.patterns()):
        topic = args.topic or args.pattern.split(".", 1)[0]
        patterns = project.patterns() + [PatternMetadata(id=args.pattern, topic=topic, name=args.pattern.replace("_", " ").replace(".", " / "), source="manual")]
        project.save_models("patterns.json", patterns)
    question.pattern = args.pattern
    question.topic = args.topic or args.pattern.split(".", 1)[0]
    question.classification_source = "manual"
    question.manual_fields.update({"pattern", "topic"})
    project.save_models("questions.json", questions)
    print(f"Set {question.question_id} to {question.pattern}; manual correction will survive reanalysis.")
    return 0


def command_profile(project: Project, args: argparse.Namespace) -> int:
    profile = project.read_json("profile.json", {})
    if args.target is not None:
        if not 0 < args.target <= float(profile.get("max_grade", 10)):
            raise ValueError("Profile target is outside the grading range.")
        profile["target_grade"] = args.target
    if args.hours is not None:
        if args.hours <= 0:
            raise ValueError("Hours must be positive.")
        profile["available_hours"] = args.hours
    mastery = profile.setdefault("topic_mastery", {})
    inferred = profile.setdefault("inferred", {})
    for assignment in args.mastery:
        if "=" not in assignment:
            raise ValueError("Mastery must use TOPIC=VALUE.")
        topic, raw_value = assignment.split("=", 1)
        value = float(raw_value)
        if not 0 <= value <= 1:
            raise ValueError("Mastery must be between 0 and 1.")
        mastery[topic] = value
        inferred[topic] = bool(args.inferred)
    project.write_json("profile.json", profile)
    print(json.dumps(profile, indent=2, ensure_ascii=False))
    return 0


def command_doctor(project: Project, _args: argparse.Namespace) -> int:
    issues: list[str] = []
    exams = project.exams()
    questions = project.questions()
    sources = project.sources()
    patterns = project.patterns()
    _check_unique("exam", [item.exam_id for item in exams], issues)
    _check_unique("question", [item.question_id for item in questions], issues)
    _check_unique("source", [item.source_id for item in sources], issues)
    _check_unique("pattern", [item.id for item in patterns], issues)
    exam_ids = {item.exam_id for item in exams}
    pattern_ids = {item.id for item in patterns}
    pattern_topics = {item.id: item.topic for item in patterns}
    for question in questions:
        if question.exam_id not in exam_ids:
            issues.append(f"{question.question_id}: missing exam {question.exam_id}")
        if question.pattern not in pattern_ids:
            issues.append(f"{question.question_id}: unknown pattern {question.pattern}")
        elif question.pattern != "unknown" and question.topic != pattern_topics[question.pattern]:
            issues.append(
                f"{question.question_id}: topic {question.topic} does not match "
                f"pattern topic {pattern_topics[question.pattern]}"
            )
        if not question.source.file:
            issues.append(f"{question.question_id}: source file is empty")
    for source in sources:
        path = Path(source.file)
        if not path.exists():
            issues.append(f"{source.source_id}: source file missing: {path}")
        elif sha256_file(path) != source.sha256:
            issues.append(f"{source.source_id}: source changed since caching: {path}")
        if source.extracted_text_file and not (project.state / source.extracted_text_file).exists():
            issues.append(f"{source.source_id}: extracted text cache missing")
    if issues:
        print("Project state has issues:")
        for issue in issues:
            print(f"  - {issue}")
        return 1
    print(f"Project state is healthy: {len(exams)} exams, {len(questions)} questions, {len(sources)} sources, {len(patterns)} patterns.")
    return 0


def _check_unique(label: str, values: list[str], issues: list[str]) -> None:
    if len(values) != len(set(values)):
        issues.append(f"duplicate {label} IDs")


def _print_summary(report: Any) -> None:
    print("Analyzed:")
    print(f"  {report.dataset['exam_variants']} exam variants")
    print(f"  {report.dataset['sittings']} sittings")
    print(f"  {report.dataset['subquestions']} subquestions")
    print("\nTop topics:")
    for index, item in enumerate(report.topic_frequencies[:5], 1):
        print(f"  {index}. {item.key} — {item.variant_count}/{item.total_variants} variants ({item.variant_rate:.1f}% historical occurrence)")
    print("\nTop patterns:")
    for index, item in enumerate(report.scores[:5], 1):
        print(f"  {index}. {item.key} — SOS {item.sos_score:.1f}, ROI {item.study_roi:.1f}")
    print("\nHistorical frequency is not a prediction probability.")


if __name__ == "__main__":
    raise SystemExit(main())
