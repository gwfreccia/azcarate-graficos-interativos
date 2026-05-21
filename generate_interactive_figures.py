"""
Local figure generator for Azcárate et al. (2025).

This script generates two interactive HTML figures from the supplementary
spreadsheet associated with the paper:

1. Within-player z-score heatmap of total weekly internal load.
2. Mean weekly total load versus within-player coefficient of variation.

Usage:
    pip install pandas plotly openpyxl
    python generate_interactive_figures.py --input "Azcarete - Supp material.xlsx" --outdir "site"

Optional local preview:
    python generate_interactive_figures.py --input "Azcarete - Supp material.xlsx" --outdir "site" --serve --port 8000
"""

from __future__ import annotations

import argparse
import http.server
import socketserver
import webbrowser
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go


def cv_percent(x: pd.Series) -> float:
    mean = x.mean()
    if mean == 0 or np.isnan(mean):
        return np.nan
    return (x.std(ddof=1) / mean) * 100


def infer_period_order(period: str) -> int:
    p = str(period).lower()
    return 0 if "pre" in p else 1


def read_weekly_data(xlsx_path: Path) -> pd.DataFrame:
    df = pd.read_excel(xlsx_path, sheet_name="Datos Matriz", header=1)

    required_cols = ["Jugador", "Periodo", "Smn_Temporada", "Variables", "Suma"]
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in the spreadsheet: {missing}")

    data = df[required_cols].dropna(
        subset=["Jugador", "Periodo", "Smn_Temporada", "Variables", "Suma"]
    ).copy()

    data["Jugador"] = data["Jugador"].astype(int)
    data["Smn_Temporada"] = data["Smn_Temporada"].astype(int)

    # TL_Caja = central-respiratory perceived load.
    # TL_Mus = local-muscular perceived load.
    data = data[data["Variables"].isin(["TL_Caja", "TL_Mus"])].copy()

    weekly = (
        data.pivot_table(
            index=["Jugador", "Periodo", "Smn_Temporada"],
            columns="Variables",
            values="Suma",
            aggfunc="sum",
        )
        .reset_index()
        .rename_axis(None, axis=1)
    )

    weekly["TL_Caja"] = weekly["TL_Caja"].fillna(0)
    weekly["TL_Mus"] = weekly["TL_Mus"].fillna(0)
    weekly["TL_total"] = weekly["TL_Caja"] + weekly["TL_Mus"]

    return weekly.sort_values(["Jugador", "Smn_Temporada"]).copy()


def wrap_html(title: str, subtitle: str, plot_html: str, note: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;
        margin: 0;
        background: #f7f4ed;
        color: #172033;
    }}
    header {{
        padding: 28px 40px 12px 40px;
    }}
    h1 {{
        margin: 0 0 8px 0;
        font-size: 28px;
        font-weight: 750;
    }}
    p {{
        max-width: 1150px;
        line-height: 1.5;
        font-size: 16px;
    }}
    .note {{
        background: #ffffff;
        border: 1px solid #ddd6c8;
        border-radius: 14px;
        padding: 14px 18px;
        margin: 12px 40px 22px 40px;
        max-width: 1150px;
    }}
    .chart-card {{
        background: #ffffff;
        border: 1px solid #ddd6c8;
        border-radius: 16px;
        margin: 24px 40px;
        padding: 10px 10px 18px 10px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.05);
    }}
    .tip {{
        margin: 8px 24px 0 24px;
        font-size: 14px;
        color: #4a5568;
    }}
</style>
</head>
<body>
<header>
    <h1>{title}</h1>
    <p>{subtitle}</p>
</header>

<div class="note">
    <strong>How to explore:</strong> hover over cells or points to inspect values. Use zoom, box selection, and double click to reset the view.
</div>

<section class="chart-card">
    {plot_html}
    <p class="tip">{note}</p>
</section>
</body>
</html>"""


def make_heatmap_html(weekly: pd.DataFrame) -> str:
    df = weekly.copy()

    df["TL_total_z"] = df.groupby("Jugador")["TL_total"].transform(
        lambda x: (x - x.mean()) / x.std(ddof=0)
    )

    heatmap_df = (
        df.pivot(index="Jugador", columns="Smn_Temporada", values="TL_total_z")
        .sort_index()
        .reindex(columns=list(range(1, 45)))
    )

    abs_df = (
        df.pivot(index="Jugador", columns="Smn_Temporada", values="TL_total")
        .sort_index()
        .reindex(columns=list(range(1, 45)))
    )

    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            z=heatmap_df.values,
            x=list(heatmap_df.columns),
            y=[f"J{j}" for j in heatmap_df.index],
            customdata=abs_df.values,
            colorbar=dict(title="Z-score"),
            hovertemplate=(
            "Player: %{y}<br>"
            "Week: %{x}<br>"
            "Within-player z-score: %{z:.2f}<br>"
            "Total weekly load: %{customdata:.0f} AU"
                "<extra></extra>"
            ),
        )
    )

    fig.add_vline(x=6.5, line_dash="dash", line_width=1)

    fig.update_layout(
        title=(
            "Heatmap — total weekly internal load normalized within each player<br>"
            "<sup>Within-player z-score: each week compared with the player's own seasonal distribution</sup>"
        ),
        xaxis_title="Season week",
        yaxis_title="Player",
        height=760,
        margin=dict(l=70, r=40, t=90, b=70),
        annotations=[
            dict(x=3.5, y=1.06, xref="x", yref="paper", text="Pre-season", showarrow=False),
            dict(x=25, y=1.06, xref="x", yref="paper", text="In-season", showarrow=False),
        ],
    )

    plot_html = fig.to_html(
        full_html=False,
        include_plotlyjs="cdn",
        config={"displaylogo": False, "responsive": True},
    )

    return wrap_html(
        title="Azcárate et al. — Within-player z-score heatmap",
        subtitle="Each week is compared with the player's own seasonal distribution, not with the squad average.",
        plot_html=plot_html,
        note="Interpretation: positive values indicate weeks above the player's own mean; negative values indicate weeks below the player's own mean.",
    )


def make_scatter_html(weekly: pd.DataFrame) -> str:
    summary = (
        weekly.groupby(["Jugador", "Periodo"])
        .agg(
            mean_TL_total=("TL_total", "mean"),
            cv_TL_total=("TL_total", cv_percent),
            n_weeks=("TL_total", "count"),
        )
        .reset_index()
    )

    summary["period_order"] = summary["Periodo"].map(infer_period_order)
    summary = summary.sort_values(["period_order", "Jugador"])

    x_ref = summary["mean_TL_total"].median()
    y_ref = summary["cv_TL_total"].median()

    fig = go.Figure()

    for period in summary["Periodo"].unique():
        sub = summary[summary["Periodo"] == period]
        fig.add_trace(
            go.Scatter(
                x=sub["mean_TL_total"],
                y=sub["cv_TL_total"],
                mode="markers+text",
                text=[f"J{j}" for j in sub["Jugador"]],
                textposition="top center",
                name=str(period),
                marker=dict(size=12, opacity=0.85),
                customdata=np.stack([sub["Jugador"], sub["n_weeks"]], axis=-1),
                hovertemplate=(
                    "Player: J%{customdata[0]}<br>"
                    "Period: " + str(period) + "<br>"
                    "Mean weekly load: %{x:.0f} AU<br>"
                    "CV: %{y:.1f}%<br>"
                    "Weeks: %{customdata[1]}"
                    "<extra></extra>"
                ),
            )
        )

    fig.add_vline(x=x_ref, line_dash="dash", line_width=1)
    fig.add_hline(y=y_ref, line_dash="dash", line_width=1)

    x_min, x_max = summary["mean_TL_total"].min(), summary["mean_TL_total"].max()
    y_min, y_max = summary["cv_TL_total"].min(), summary["cv_TL_total"].max()
    x_pad = (x_max - x_min) * 0.12
    y_pad = (y_max - y_min) * 0.18

    fig.update_xaxes(range=[x_min - x_pad, x_max + x_pad])
    fig.update_yaxes(range=[y_min - y_pad, y_max + y_pad])

    fig.update_layout(
        title=(
            "Scatter — mean total weekly internal load versus individual variability<br>"
            "<sup>Each point represents one player in one seasonal period</sup>"
        ),
        xaxis_title="Mean total weekly internal load (AU)",
        yaxis_title="Coefficient of variation of total weekly internal load (%)",
        height=760,
        margin=dict(l=80, r=40, t=90, b=70),
        legend_title="Period",
        annotations=[
            dict(
                x=x_min, y=y_max,
                text="Low mean<br>High variability",
                showarrow=False, xanchor="left", yanchor="top",
            ),
            dict(
                x=x_max, y=y_max,
                text="High mean<br>High variability",
                showarrow=False, xanchor="right", yanchor="top",
            ),
            dict(
                x=x_min, y=y_min,
                text="Low mean<br>Low variability",
                showarrow=False, xanchor="left", yanchor="bottom",
            ),
            dict(
                x=x_max, y=y_min,
                text="High mean<br>Low variability",
                showarrow=False, xanchor="right", yanchor="bottom",
            ),
        ],
    )

    plot_html = fig.to_html(
        full_html=False,
        include_plotlyjs="cdn",
        config={"displaylogo": False, "responsive": True},
    )

    return wrap_html(
        title="Azcárate et al. — Mean load versus CV",
        subtitle="The mean summarizes accumulated load; the coefficient of variation summarizes how unstable that load was.",
        plot_html=plot_html,
        note="Interpretation: players higher on the plot had greater variability. Players farther to the right had greater mean total weekly load.",
    )


def write_files(weekly: pd.DataFrame, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)

    (outdir / "heatmap_zscore.html").write_text(make_heatmap_html(weekly), encoding="utf-8")
    (outdir / "scatter_media_cv.html").write_text(make_scatter_html(weekly), encoding="utf-8")

    index = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Azcárate — interactive figures</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif; background:#f7f4ed; color:#172033; padding:40px; }
a { display:block; margin:16px 0; font-size:22px; color:#143c66; }
</style>
</head>
<body>
<h1>Azcárate et al. — interactive figures</h1>
<a href="heatmap_zscore.html">1. Within-player z-score heatmap</a>
<a href="scatter_media_cv.html">2. Mean weekly load versus CV</a>
</body>
</html>"""
    (outdir / "index.html").write_text(index, encoding="utf-8")


def start_server(outdir: Path, port: int, open_browser: bool) -> None:
    handler = http.server.SimpleHTTPRequestHandler

    class Handler(handler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(outdir), **kwargs)

    with socketserver.TCPServer(("", port), Handler) as httpd:
        print("\nLocal server started.")
        print(f"Index page:            http://localhost:{port}/")
        print(f"Heatmap z-score:      http://localhost:{port}/heatmap_zscore.html")
        print(f"Mean load versus CV:   http://localhost:{port}/scatter_media_cv.html")
        print("\nPress CTRL+C to stop the server.\n")

        if open_browser:
            webbrowser.open(f"http://localhost:{port}/heatmap_zscore.html")
            webbrowser.open(f"http://localhost:{port}/scatter_media_cv.html")

        httpd.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="Azcarete - Supp material.xlsx", help="Path to the supplementary Excel file.")
    parser.add_argument("--outdir", default="azcarate_localhost", help="Directory where the HTML files will be saved.")
    parser.add_argument("--port", type=int, default=8000, help="Localhost port.")
    parser.add_argument("--serve", action="store_true", help="Start a local preview server after generating the files.")
    parser.add_argument("--no-open", action="store_true", help="Do not open the browser automatically when using --serve.")
    args = parser.parse_args()

    input_path = Path(args.input)
    outdir = Path(args.outdir)

    weekly = read_weekly_data(input_path)
    write_files(weekly, outdir)

    print(f"Interactive figures saved to: {outdir.resolve()}")
    print(f"- {outdir / 'heatmap_zscore.html'}")
    print(f"- {outdir / 'scatter_media_cv.html'}")

    if args.serve:
        start_server(outdir=outdir, port=args.port, open_browser=not args.no_open)


if __name__ == "__main__":
    main()
