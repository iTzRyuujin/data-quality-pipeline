from dataclasses import dataclass, field
from typing import Literal
import numpy as np
import pandas as pd


@dataclass
class Issue:
    column: str
    kind: Literal["missing", "range_violation", "outlier", "drift"]
    severity: Literal["warning", "critical"]
    message: str
    indices: list = field(default_factory=list)


def validate(df: pd.DataFrame, rules: dict) -> list[Issue]:
    issues = []
    general = rules.get("general", {})
    columns_cfg = rules.get("columns", {})

    missing_threshold = general.get("missing_threshold", 0.05)

    for col, cfg in columns_cfg.items():
        if col not in df.columns:
            continue

        series = df[col]

      
        missing_rate = series.isna().mean()
        if missing_rate > 0:
            severity = "critical" if missing_rate > missing_threshold else "warning"
            issues.append(Issue(
                column=col,
                kind="missing",
                severity=severity,
                message=f"{missing_rate:.1%} missing values ({series.isna().sum()} rows)",
                indices=series[series.isna()].index.tolist(),
            ))

        clean = series.dropna()

        
        col_min = cfg.get("min")
        col_max = cfg.get("max")
        if col_min is not None:
            below = clean[clean < col_min]
            if not below.empty:
                issues.append(Issue(
                    column=col,
                    kind="range_violation",
                    severity="critical",
                    message=f"{len(below)} values below min ({col_min}). Min found: {below.min():.3f}",
                    indices=below.index.tolist(),
                ))
        if col_max is not None:
            above = clean[clean > col_max]
            if not above.empty:
                issues.append(Issue(
                    column=col,
                    kind="range_violation",
                    severity="critical",
                    message=f"{len(above)} values above max ({col_max}). Max found: {above.max():.3f}",
                    indices=above.index.tolist(),
                ))

        
        method = cfg.get("outlier_method", "zscore")
        threshold = cfg.get("outlier_threshold", 3.0)

        if method == "zscore":
            z = np.abs((clean - clean.mean()) / clean.std())
            outliers = clean[z > threshold]
        else:  # iqr
            q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
            iqr = q3 - q1
            outliers = clean[(clean < q1 - threshold * iqr) | (clean > q3 + threshold * iqr)]

        if not outliers.empty:
            issues.append(Issue(
                column=col,
                kind="outlier",
                severity="warning",
                message=f"{len(outliers)} statistical outliers detected ({method}, threshold={threshold})",
                indices=outliers.index.tolist(),
            ))

        
        if cfg.get("check_drift", False):
            window = cfg.get("drift_window", 50)
            drift_threshold = cfg.get("drift_threshold", 5.0)
            if len(clean) >= window:
                baseline = clean.iloc[:window].mean()
                rolling_mean = clean.rolling(window).mean().dropna()
                drift = (rolling_mean - baseline).abs()
                drifted = drift[drift > drift_threshold]
                if not drifted.empty:
                    max_drift = drift.max()
                    issues.append(Issue(
                        column=col,
                        kind="drift",
                        severity="warning",
                        message=f"Signal drift detected. Max deviation from baseline: {max_drift:.3f} (threshold={drift_threshold})",
                        indices=drifted.index.tolist(),
                    ))

    return issues
