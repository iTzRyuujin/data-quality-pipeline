from pathlib import Path
import matplotlib
matplotlib.use("Agg")  # non-interactive backend for CLI use
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd


def generate_plots(df: pd.DataFrame, columns: list[str], issues_by_col: dict, output_dir: str) -> dict[str, str]:
    
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    plot_paths = {}

    time_col = "timestamp" if "timestamp" in df.columns else None

    for col in columns:
        if col not in df.columns:
            continue

        fig, ax = plt.subplots(figsize=(12, 4))
        x = df[time_col] if time_col else df.index
        ax.plot(x, df[col], linewidth=0.8, color="#2563eb", label=col)

        
        flagged_indices = set()
        for issue in issues_by_col.get(col, []):
            flagged_indices.update(issue.indices)

        if flagged_indices:
            flag_x = df.loc[list(flagged_indices), time_col] if time_col else list(flagged_indices)
            flag_y = df.loc[list(flagged_indices), col]
            ax.scatter(flag_x, flag_y, color="#dc2626", s=20, zorder=5, label="Flagged")

        ax.set_title(f"{col}", fontsize=13, fontweight="bold")
        ax.set_xlabel("Time" if time_col else "Index")
        ax.set_ylabel(col)
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)

        if time_col:
            fig.autofmt_xdate()

        plt.tight_layout()
        out_path = str(Path(output_dir) / f"{col}.png")
        fig.savefig(out_path, dpi=120)
        plt.close(fig)
        plot_paths[col] = out_path

    return plot_paths
