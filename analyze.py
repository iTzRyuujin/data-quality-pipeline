"""
Automated Data Quality & Analysis Pipeline
Usage:
    python analyze.py --input data/sensor_data.csv
    python analyze.py --input data/sensor_data.csv --config config/default_rules.yaml --output reports/
"""
import argparse
import sys
from pathlib import Path

import yaml

from src.loader import load_data
from src.reporter import generate_report
from src.validator import validate
from src.visualizer import generate_plots


def load_config(path: str) -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def compute_stats(df, columns):
    stats = {}
    for col in columns:
        if col not in df.columns:
            continue
        s = df[col].dropna()
        stats[col] = {
            "count": int(s.count()),
            "missing": int(df[col].isna().sum()),
            "mean": round(float(s.mean()), 4),
            "std": round(float(s.std()), 4),
            "min": round(float(s.min()), 4),
            "25%": round(float(s.quantile(0.25)), 4),
            "median": round(float(s.median()), 4),
            "75%": round(float(s.quantile(0.75)), 4),
            "max": round(float(s.max()), 4),
        }
    return stats


def main():
    parser = argparse.ArgumentParser(description="Sensor data quality analysis pipeline")
    parser.add_argument("--input", required=True, help="Path to CSV or Excel file")
    parser.add_argument("--config", default="config/default_rules.yaml")
    parser.add_argument("--output", default="reports/")
    args = parser.parse_args()

    print(f"\n{'='*50}")
    print(f"  Data Quality Pipeline")
    print(f"  Input:  {args.input}")
    print(f"{'='*50}\n")

    df = load_data(args.input)
    print(f"[1/4] Loaded {len(df)} rows x {len(df.columns)} columns")

    rules = load_config(args.config)
    configured_cols = list(rules.get("columns", {}).keys())
    print(f"[2/4] Checking {len(configured_cols)} columns")

    issues = validate(df, rules)
    critical = [i for i in issues if i.severity == "critical"]
    warnings = [i for i in issues if i.severity == "warning"]
    print(f"[3/4] Validation: {len(critical)} critical, {len(warnings)} warnings")

    stats = compute_stats(df, configured_cols)
    plots_dir = str(Path(args.output) / "plots")
    issues_by_col = {}
    for issue in issues:
        issues_by_col.setdefault(issue.column, []).append(issue)
    plot_paths = generate_plots(df, configured_cols, issues_by_col, plots_dir)

    stem = Path(args.input).stem
    generate_report(
        args.input, stats, issues, plot_paths,
        str(Path(args.output) / f"{stem}_report.md")
    )
    print(f"[4/4] Done")

    print(f"\n{'='*50}")
    print(f"  Result: {'FAIL' if critical else 'PASS'}")
    for issue in issues:
        prefix = "[!!]" if issue.severity == "critical" else "[!] "
        print(f"  {prefix} [{issue.column}] {issue.message}")
    print(f"{'='*50}\n")

    sys.exit(1 if critical else 0)


if __name__ == "__main__":
    main()
