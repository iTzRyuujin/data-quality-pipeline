from datetime import datetime
from pathlib import Path
from src.validator import Issue


KIND_LABEL = {
    "missing": "Missing Values",
    "range_violation": "Range Violation",
    "outlier": "Outlier",
    "drift": "Signal Drift",
}


def generate_report(
    input_file: str,
    stats: dict,
    issues: list[Issue],
    plot_paths: dict,
    output_path: str,
) -> None:
    issues_by_col: dict[str, list[Issue]] = {}
    for issue in issues:
        issues_by_col.setdefault(issue.column, []).append(issue)

    critical = sum(1 for i in issues if i.severity == "critical")
    warnings = sum(1 for i in issues if i.severity == "warning")
    status = "PASS" if not critical else "FAIL"

    lines = [
        "# Data Quality Report",
        "",
        f"**File:** `{input_file}`  ",
        f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Result:** {status} — {critical} critical, {warnings} warnings",
        "",
        "---",
        "",
        "## Statistics",
        "",
    ]

    for col, s in stats.items():
        lines.append(f"### {col}")
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        for k, v in s.items():
            lines.append(f"| {k} | {v} |")
        lines.append("")

    lines += ["---", "", "## Issues", ""]

    if not issues:
        lines.append("No issues detected.")
    else:
        for col, col_issues in issues_by_col.items():
            lines.append(f"### {col}")
            for issue in col_issues:
                prefix = "[!!]" if issue.severity == "critical" else "[!] "
                lines.append(f"- {prefix} **{KIND_LABEL[issue.kind]}:** {issue.message}")
            lines.append("")

    lines += ["---", "", "## Plots", ""]
    for col, path in plot_paths.items():
        lines.append(f"### {col}")
        lines.append(f"![{col}]({path})")
        lines.append("")

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text("\n".join(lines), encoding="utf-8")
    print(f"  -> Report: {output_path}")
