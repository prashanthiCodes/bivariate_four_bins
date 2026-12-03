import json
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "frontend" / "public" / "data"
    / "chicago_housing_tracts.geojson"
)

OUTPUT_DIR = ROOT / "analysis" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    geo_data = json.load(file)

df = pd.json_normalize(
    [feature["properties"] for feature in geo_data["features"]]
)

variables = {
    "Single-Family Housing Price": (
        "SFH_Price_2024", "SFH_Price_2029"
    ),
    "Two-to-Four-Unit Housing Price": (
        "TWOFOUR_Price_2024", "TWOFOUR_Price_2029"
    ),
    "Median Household Income": (
        "HH_Med_Inc_E_2024", "HH_Med_Inc_E_2029"
    ),
}

results = []

for variable, (col_2024, col_2029) in variables.items():
    baseline = pd.to_numeric(df[col_2024], errors="coerce").dropna()
    comparison = pd.to_numeric(df[col_2029], errors="coerce")

    original_thresholds = baseline.quantile([0.25, 0.50, 0.75])

    lower = baseline.quantile(0.01)
    upper = baseline.quantile(0.99)

    trimmed = baseline[(baseline >= lower) & (baseline <= upper)]
    trimmed_thresholds = trimmed.quantile([0.25, 0.50, 0.75])

    for method, thresholds in [
        ("Original", original_thresholds),
        ("Trimmed 1% at each tail", trimmed_thresholds),
    ]:
        bins = [-float("inf")] + thresholds.tolist() + [float("inf")]

        for year, values in [
            ("2024", baseline),
            ("2029", comparison),
        ]:
            categories = pd.cut(
                values,
                bins=bins,
                labels=["Bin 1", "Bin 2", "Bin 3", "Bin 4"],
                include_lowest=True,
            )

            counts = categories.value_counts(sort=False)

            for category in ["Bin 1", "Bin 2", "Bin 3", "Bin 4"]:
                results.append({
                    "Variable": variable,
                    "Threshold Method": method,
                    "Year": year,
                    "Category": category,
                    "Count": int(counts.get(category, 0)),
                    "Percentage": round(
                        counts.get(category, 0) / categories.notna().sum() * 100,
                        2
                    ) if categories.notna().sum() else 0,
                    "Threshold 1": thresholds.iloc[0],
                    "Threshold 2": thresholds.iloc[1],
                    "Threshold 3": thresholds.iloc[2],
                })

output = pd.DataFrame(results)

output.to_excel(
    OUTPUT_DIR / "outlier_threshold_comparison.xlsx",
    index=False,
)

output.to_csv(
    OUTPUT_DIR / "outlier_threshold_comparison.csv",
    index=False,
)

print("Outlier threshold comparison completed.")
print(f"Output: {OUTPUT_DIR / 'outlier_threshold_comparison.xlsx'}")
print(output.to_string(index=False))