import json
from pathlib import Path

import numpy as np
import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_DIR
    / "frontend"
    / "public"
    / "data"
    / "chicago_housing_tracts.geojson"
)

OUTPUT_DIR = PROJECT_DIR / "analysis" / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# VARIABLES
# --------------------------------------------------

VARIABLES = {
    "Single-Family Housing Price": {
        "2024": "SFH_Price_2024",
        "2029": "SFH_Price_2029",
    },
    "Two-to-Four-Unit Housing Price": {
        "2024": "TWOFOUR_Price_2024",
        "2029": "TWOFOUR_Price_2029",
    },
    "Median Household Income": {
        "2024": "HH_Med_Inc_E_2024",
        "2029": "HH_Med_Inc_E_2029",
    },
}

BIN_COUNTS = [3, 4]


# --------------------------------------------------
# LOAD GEOJSON
# --------------------------------------------------

print("\nLoading GeoJSON data...")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    geojson = json.load(file)

df = pd.json_normalize(
    [feature["properties"] for feature in geojson["features"]]
)

print(f"Total census tracts: {len(df)}")


# --------------------------------------------------
# QUANTILE ANALYSIS
# --------------------------------------------------

threshold_records = []
category_records = []

for variable_name, columns in VARIABLES.items():

    baseline_column = columns["2024"]
    future_column = columns["2029"]

    baseline = pd.to_numeric(
        df[baseline_column], errors="coerce"
    )

    future = pd.to_numeric(
        df[future_column], errors="coerce"
    )

    print(f"\nAnalyzing: {variable_name}")

    for number_of_bins in BIN_COUNTS:

        probabilities = np.linspace(
            0, 1, number_of_bins + 1
        )

        quantiles = baseline.dropna().quantile(
            probabilities
        )

        thresholds = quantiles.iloc[1:-1].tolist()

        # Ensure thresholds are unique
        if len(set(thresholds)) != len(thresholds):
            raise ValueError(
                f"Duplicate quantile thresholds for "
                f"{variable_name}, {number_of_bins} bins."
            )

        bin_edges = [
            -np.inf,
            *thresholds,
            np.inf,
        ]

        labels = [
            f"Bin {i}"
            for i in range(1, number_of_bins + 1)
        ]

        # Record thresholds
        for index, threshold in enumerate(
            thresholds, start=1
        ):
            threshold_records.append({
                "Variable": variable_name,
                "Number of Bins": number_of_bins,
                "Boundary": f"Boundary {index}",
                "2024 Threshold": threshold,
            })

        # Apply the SAME 2024-derived thresholds
        # to both years
        for year, values in [
            ("2024", baseline),
            ("2029", future),
        ]:

            categorized = pd.cut(
                values,
                bins=bin_edges,
                labels=labels,
                include_lowest=True,
            )

            valid_count = categorized.notna().sum()

            for label in labels:

                count = (
                    categorized == label
                ).sum()

                percentage = (
                    count / valid_count * 100
                    if valid_count > 0
                    else np.nan
                )

                category_records.append({
                    "Variable": variable_name,
                    "Number of Bins": number_of_bins,
                    "Year": year,
                    "Category": label,
                    "Tract Count": int(count),
                    "Percentage": percentage,
                    "Valid Observations": int(valid_count),
                })


# --------------------------------------------------
# CREATE OUTPUT TABLES
# --------------------------------------------------

threshold_df = pd.DataFrame(threshold_records)
category_df = pd.DataFrame(category_records)

output_file = OUTPUT_DIR / "quantile_analysis.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    threshold_df.to_excel(
        writer,
        sheet_name="Quantile Thresholds",
        index=False,
    )

    category_df.to_excel(
        writer,
        sheet_name="Category Distribution",
        index=False,
    )


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 75)
print("2024-DERIVED QUANTILE THRESHOLDS")
print("=" * 75)

print(
    threshold_df.to_string(
        index=False,
        formatters={
            "2024 Threshold": lambda x: f"${x:,.2f}"
        },
    )
)

print("\n" + "=" * 75)
print("CATEGORY DISTRIBUTION: 2024 AND 2029")
print("=" * 75)

print(
    category_df.to_string(
        index=False,
        formatters={
            "Percentage": lambda x: f"{x:.2f}%"
        },
    )
)

print("\nAnalysis completed successfully.")
print(f"Excel output: {output_file}")