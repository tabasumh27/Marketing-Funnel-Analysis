import os
import pandas as pd
import base64
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
import matplotlib.pyplot as plt

def img_to_base64(img_path):
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")

def render_table(csv_path):
    df = pd.read_csv(csv_path)
    return df.to_html(classes="table table-striped", index=False, border=0)

def main():
    root = Path(__file__).parent.parent
    template_dir = root / "templates"
    env = Environment(loader=FileSystemLoader(str(template_dir)))
    template = env.get_template("portfolio.html.j2")

    # Load tables
    funnel_table = render_table(root / "outputs/tables/funnel_overview.csv")
    segment_tables = {}
    for seg in ["origin", "business_segment", "lead_type", "lead_behaviour_profile"]:
        seg_path = root / f"outputs/tables/segment_summary_{seg}.csv"
        if seg_path.exists():
            segment_tables[seg] = render_table(seg_path)
    model_metrics = render_table(root / "outputs/tables/model_metrics.csv")
    lift_table = render_table(root / "outputs/tables/decile_lift_table.csv")

    # Load images as base64
    figures = {}
    fig_dir = root / "outputs/figures"
    for fig in ["stage_counts.png", "win_rate_by_origin.png", "feature_importance.png", "lift_chart.png", "roc_curve.png", "pr_curve.png", "calibration_curve.png"]:
        fig_path = fig_dir / fig
        if fig_path.exists():
            figures[fig] = img_to_base64(fig_path)

    html = template.render(
        funnel_table=funnel_table,
        segment_tables=segment_tables,
        model_metrics=model_metrics,
        lift_table=lift_table,
        figures=figures,
    )
    out_path = root / "reports/portfolio_dashboard.html"
    with open(out_path, "w") as f:
        f.write(html)
    print(f"Portfolio HTML written to {out_path}")

if __name__ == "__main__":
    main()
