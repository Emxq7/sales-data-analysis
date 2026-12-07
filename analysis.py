"""Analyze transaction-level sales data and export business performance reports."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "sales.csv"
OUTPUT = ROOT / "output"
REQUIRED_COLUMNS = {"date", "order_id", "product", "quantity", "unit_price"}


def load_data(path: Path) -> pd.DataFrame:
    """Load, validate, and derive transaction revenue from a CSV dataset."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Sales dataset not found: {path}")

    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if df.empty:
        raise ValueError("Sales dataset contains no records")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["order_id"] = df["order_id"].astype("string").str.strip()
    df["product"] = df["product"].astype("string").str.strip()
    for column in ("quantity", "unit_price"):
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(subset=list(REQUIRED_COLUMNS)).copy()
    df = df[
        (df["order_id"] != "")
        & (df["product"] != "")
        & (df["quantity"] > 0)
        & (df["unit_price"] >= 0)
    ].copy()
    if df.empty:
        raise ValueError("No valid sales records remain after data validation")

    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df.sort_values(["date", "order_id", "product"]).reset_index(drop=True)


def build_summaries(df: pd.DataFrame):
    """Return product/month aggregates and headline commercial KPIs."""
    if df.empty:
        raise ValueError("Cannot summarize an empty sales dataset")

    by_product = (
        df.groupby("product", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            units_sold=("quantity", "sum"),
            order_count=("order_id", "nunique"),
        )
        .sort_values(["revenue", "product"], ascending=[False, True])
        .reset_index(drop=True)
    )
    by_month = (
        df.groupby("month", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            transactions=("order_id", "nunique"),
            units_sold=("quantity", "sum"),
        )
        .sort_values("month")
        .reset_index(drop=True)
    )

    order_revenue = df.groupby("order_id")["revenue"].sum()
    total_revenue = float(df["revenue"].sum())
    metrics = {
        "transactions": int(df["order_id"].nunique()),
        "units_sold": int(df["quantity"].sum()),
        "total_revenue": round(total_revenue, 2),
        "average_transaction_value": round(float(order_revenue.mean()), 2),
        "products_sold": int(df["product"].nunique()),
        "top_product_by_revenue": str(by_product.iloc[0]["product"]),
        "top_product_revenue": round(float(by_product.iloc[0]["revenue"]), 2),
        "reporting_period_start": str(df["date"].min().date()),
        "reporting_period_end": str(df["date"].max().date()),
    }
    return by_product, by_month, metrics


def save_monthly_chart(by_month: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    ax.plot(by_month["month"], by_month["revenue"], marker="o", linewidth=2)
    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue")
    ax.grid(axis="y", alpha=0.25)
    ax.tick_params(axis="x", rotation=30)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def save_product_chart(by_product: pd.DataFrame, path: Path, top_n: int = 10) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    chart_data = by_product.head(top_n).sort_values("revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(10, max(4.5, 0.45 * len(chart_data))))
    ax.barh(chart_data["product"], chart_data["revenue"])
    ax.set_title(f"Top {len(chart_data)} Products by Revenue")
    ax.set_xlabel("Revenue")
    ax.set_ylabel("Product")
    ax.grid(axis="x", alpha=0.25)
    fig.tight_layout()
    fig.savefig(path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def run_analysis(data_path: Path = DATA_PATH, output_dir: Path = OUTPUT, top_n: int = 10):
    if top_n < 1:
        raise ValueError("top_n must be positive")
    df = load_data(data_path)
    by_product, by_month, metrics = build_summaries(df)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    by_product.to_csv(output_dir / "revenue_by_product.csv", index=False)
    by_month.to_csv(output_dir / "revenue_by_month.csv", index=False)
    pd.DataFrame([metrics]).to_csv(output_dir / "key_metrics.csv", index=False)
    (output_dir / "key_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    save_monthly_chart(by_month, output_dir / "monthly_revenue.png")
    save_product_chart(by_product, output_dir / "revenue_by_product.png", top_n=top_n)
    return metrics


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DATA_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--top-n", type=int, default=10)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        metrics = run_analysis(args.input, args.output, top_n=args.top_n)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        parser.error(str(exc))
        return 2

    print("Sales analysis completed")
    for name, value in metrics.items():
        print(f"{name.replace('_', ' ').title()}: {value}")
    print(f"Reports and visualizations: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
