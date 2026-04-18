# Automated Data Quality & Analysis Pipeline

A configurable CLI tool that validates, analyzes, and reports on sensor and measurement data. Built for engineering environments where data quality directly impacts downstream decision-making — catches range violations, statistical anomalies, and signal drift before they reach analysis pipelines.

## Features

- **Range violation detection** — flags values outside defined physical limits (critical severity)
- **Statistical outlier detection** — Z-score and IQR methods, configurable per column
- **Signal drift detection** — rolling mean deviation from a stable baseline window
- **Missing value analysis** — configurable severity thresholds (warning vs. critical)
- **Automated visualizations** — time-series plots with flagged anomalies highlighted in red
- **Structured Markdown reports** — auto-generated per run with statistics, issues, and plots
- **YAML-driven configuration** — adapt to any dataset without touching source code

## Quickstart

```bash
# Install dependencies
pip install -r requirements.txt

# Generate sample sensor data (500 rows, injected anomalies)
python data/generate_sample.py

# Run the pipeline
python analyze.py --input data/sensor_data.csv

# Custom config or output directory
python analyze.py --input data/sensor_data.csv --config config/default_rules.yaml --output reports/
```

## Example Output

```
==================================================
  Data Quality Pipeline
  Input:  data/sensor_data.csv
==================================================

[1/4] Loaded 500 rows x 6 columns
[2/4] Checking 5 columns
[3/4] Validation: 3 critical, 4 warnings
[4/4] Done

==================================================
  Result: FAIL
  [!!] [temperature] 2 values above max (85.0). Max found: 120.000
  [!!] [temperature] 8 missing values (1.6%)
  [!]  [temperature] Signal drift detected. Max deviation: 28.4 (threshold=5.0)
  ...
==================================================
```

Exit code `0` = no critical issues, `1` = critical issues found — CI/CD pipeline friendly.

## Configuration

Edit `config/default_rules.yaml` to adapt to your dataset. Each column can have its own detection method, thresholds, and drift settings:

```yaml
general:
  missing_threshold: 0.05   # max 5% missing per column

columns:
  temperature:
    min: 15.0
    max: 85.0
    unit: "°C"
    outlier_method: zscore   # or: iqr
    outlier_threshold: 3.0
    check_drift: true
    drift_window: 50         # baseline window size
    drift_threshold: 5.0     # max deviation from baseline mean
```

## Detection Methods

| Method | How it works | Best for |
|--------|--------------|----------|
| **Range check** | Hard min/max bounds from config | Physical limits (voltage, pressure) |
| **Z-score** | Flags values > N standard deviations from mean | Normally distributed signals |
| **IQR** | Flags values > N × interquartile range beyond Q1/Q3 | Skewed or non-normal distributions |
| **Rolling drift** | Detects gradual deviation of rolling mean from baseline | Sensor degradation, calibration drift |

## Project Structure

```
data-quality-pipeline/
├── analyze.py              # CLI entry point
├── config/
│   └── default_rules.yaml  # Validation rules (YAML)
├── src/
│   ├── loader.py           # CSV / Excel ingestion
│   ├── validator.py        # All quality checks
│   ├── visualizer.py       # Time-series plots with anomaly markers
│   └── reporter.py         # Markdown report generation
├── data/
│   └── generate_sample.py  # Reproducible sample data with injected faults
└── requirements.txt
```

## Tech Stack

- **Python 3.10+**
- `pandas`, `numpy` — data processing and statistical checks
- `matplotlib` — time-series visualization (non-interactive Agg backend for CLI use)
- `PyYAML` — configuration parsing
