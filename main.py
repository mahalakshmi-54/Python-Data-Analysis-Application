"""Python Data Analysis Application - Codomax Module 04.
Uses a local sample CSV and demonstrates a simple REST API request.
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt
import requests

DATA_FILE = Path("sales_data.csv")
REPORT_FILE = Path("analysis_report.txt")


def load_dataset(path=DATA_FILE):
    """Load the sales CSV into a Pandas DataFrame."""
    return pd.read_csv(path)


def clean_dataset(df):
    """Return a cleaned copy: remove duplicates and handle missing values."""
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()
    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce")
    cleaned["unit_price"] = pd.to_numeric(cleaned["unit_price"], errors="coerce")
    cleaned["customer_rating"] = pd.to_numeric(cleaned["customer_rating"], errors="coerce")
    cleaned = cleaned.dropna(subset=["order_id", "product", "quantity", "unit_price"])
    cleaned["region"] = cleaned["region"].fillna("Unknown")
    cleaned["revenue"] = cleaned["quantity"] * cleaned["unit_price"]
    return cleaned


def analyze_dataset(df):
    """Calculate key summary metrics and grouped results."""
    summary = {
        "total_orders": int(df["order_id"].nunique()),
        "total_quantity": int(df["quantity"].sum()),
        "total_revenue": round(float(df["revenue"].sum()), 2),
        "average_order_revenue": round(float(df.groupby("order_id")["revenue"].sum().mean()), 2),
    }
    category_revenue = df.groupby("category")["revenue"].sum().sort_values(ascending=False)
    region_revenue = df.groupby("region")["revenue"].sum().sort_values(ascending=False)
    return summary, category_revenue, region_revenue


def create_charts(df, category_revenue, region_revenue):
    """Save two charts as PNG images."""
    category_revenue.plot(kind="bar", title="Revenue by Category", ylabel="Revenue")
    plt.tight_layout()
    plt.savefig("revenue_by_category.png")
    plt.close()

    region_revenue.plot(kind="bar", title="Revenue by Region", ylabel="Revenue")
    plt.tight_layout()
    plt.savefig("revenue_by_region.png")
    plt.close()


def fetch_api_sample():
    """Fetch sample JSON data from a public demo API."""
    url = "https://jsonplaceholder.typicode.com/todos/1"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": f"API request could not be completed: {error}"}


def write_report(summary, category_revenue, region_revenue, api_data):
    lines = [
        "PYTHON DATA ANALYSIS REPORT",
        "===========================",
        f"Total orders: {summary['total_orders']}",
        f"Total quantity sold: {summary['total_quantity']}",
        f"Total revenue: {summary['total_revenue']}",
        f"Average order revenue: {summary['average_order_revenue']}",
        "",
        "Revenue by category:",
        category_revenue.to_string(),
        "",
        "Revenue by region:",
        region_revenue.to_string(),
        "",
        "Sample API JSON response:",
        json.dumps(api_data, indent=2),
    ]
    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")


def main():
    try:
        raw_df = load_dataset()
        cleaned_df = clean_dataset(raw_df)
        summary, category_revenue, region_revenue = analyze_dataset(cleaned_df)
        create_charts(cleaned_df, category_revenue, region_revenue)
        api_data = fetch_api_sample()
        write_report(summary, category_revenue, region_revenue, api_data)

        print("\n--- Analysis Summary ---")
        for key, value in summary.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print("\nRevenue by category:\n", category_revenue)
        print("\nRevenue by region:\n", region_revenue)
        print("\nCreated: analysis_report.txt, revenue_by_category.png, revenue_by_region.png")
        print("\nSample API response:\n", json.dumps(api_data, indent=2))
    except FileNotFoundError:
        print(f"Dataset not found: {DATA_FILE}. Keep sales_data.csv beside main.py.")
    except (pd.errors.ParserError, ValueError, OSError) as error:
        print(f"Data processing error: {error}")


if __name__ == "__main__":
    main()
