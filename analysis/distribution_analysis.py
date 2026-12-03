
from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "frontend"
    / "public"
    / "data"
    / "chicago_housing_tracts.geojson"
)

OUTPUT_DIR = PROJECT_ROOT / "analysis" / "outputs"
FIGURE_DIR = OUTPUT_DIR / "distribution_histograms"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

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

sns.set_theme(style="whitegrid")


# --------------------------------------------------
# 2. LOAD DATA
# --------------------------------------------------

print("\nLoading GeoJSON data...")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    geo_data = json.load(file)

properties = pd.json_normalize(
    [feature["properties"] for feature in geo_data["features"]]
)

print(f"Total census tracts: {len(properties)}")


# --------------------------------------------------
# 3. ANALYZE DISTRIBUTIONS
# --------------------------------------------------

distribution_results = []
outlier_results = []

for variable_name, year_columns in VARIABLES.items():

    for year, column in year_columns.items():

        values = pd.to_numeric(
            properties[column],
            errors="coerce"
        ).dropna()

        if values.empty:
            continue

        q01 = values.quantile(0.01)
        q25 = values.quantile(0.25)
        q50 = values.quantile(0.50)
        q75 = values.quantile(0.75)
        q99 = values.quantile(0.99)

        distribution_results.append({
            "Variable": variable_name,
            "Year": year,
            "Valid Observations": len(values),
            "Minimum": values.min(),
            "1st Percentile": q01,
            "Q1": q25,
            "Median": q50,
            "Q3": q75,
            "99th Percentile": q99,
            "Maximum": values.max(),
            "IQR": q75 - q25,
            "Skewness": values.skew(),
            "Excess Kurtosis": values.kurt(),
        })

        # Outlier sensitivity: exclude bottom and top 1%
        trimmed = values[
            (values >= q01) & (values <= q99)
        ]

        outlier_results.append({
            "Variable": variable_name,
            "Year": year,
            "Original Count": len(values),
            "1st Percentile Cutoff": q01,
            "99th Percentile Cutoff": q99,
            "Observations Retained": len(trimmed),
            "Observations Excluded": len(values) - len(trimmed),
            "Original Mean": values.mean(),
            "Trimmed Mean": trimmed.mean(),
            "Original Median": values.median(),
            "Trimmed Median": trimmed.median(),
            "Original Skewness": values.skew(),
            "Trimmed Skewness": trimmed.skew(),
        })

        # --------------------------------------------------
        # 4. CREATE HISTOGRAM
        # --------------------------------------------------

        fig, ax = plt.subplots(figsize=(10, 6))

        sns.histplot(
            values,
            bins=30,
            kde=True,
            ax=ax
        )

        ax.axvline(
            values.mean(),
            linestyle="--",
            linewidth=2,
            label=f"Mean: ${values.mean():,.0f}"
        )

        ax.axvline(
            values.median(),
            linestyle="-.",
            linewidth=2,
            label=f"Median: ${values.median():,.0f}"
        )

        ax.axvline(
            q01,
            color="red",
            linestyle=":",
            label=f"1st percentile: ${q01:,.0f}"
        )

        ax.axvline(
            q99,
            color="purple",
            linestyle=":",
            label=f"99th percentile: ${q99:,.0f}"
        )

        ax.set_title(
            f"{variable_name} Distribution - {year}",
            fontsize=14
        )

        ax.set_xlabel("Value ($)")
        ax.set_ylabel("Number of Census Tracts")
        ax.legend()
        fig.tight_layout()

        safe_name = (
            variable_name.lower()
            .replace(" ", "_")
            .replace("-", "_")
        )

        figure_path = (
            FIGURE_DIR / f"{safe_name}_{year}.png"
        )

        fig.savefig(figure_path, dpi=300)
        plt.close(fig)

        print(
            f"Created histogram: {figure_path.name}"
        )


# --------------------------------------------------
# 5. EXPORT RESULTS
# --------------------------------------------------

distribution_df = pd.DataFrame(distribution_results)
outlier_df = pd.DataFrame(outlier_results)

excel_path = OUTPUT_DIR / "distribution_analysis.xlsx"

with pd.ExcelWriter(excel_path) as writer:
    distribution_df.to_excel(
        writer,
        sheet_name="Distribution Statistics",
        index=False
    )

    outlier_df.to_excel(
        writer,
        sheet_name="Outlier Sensitivity",
        index=False
    )

distribution_df.to_csv(
    OUTPUT_DIR / "distribution_statistics.csv",
    index=False
)

outlier_df.to_csv(
    OUTPUT_DIR / "outlier_sensitivity.csv",
    index=False
)


# --------------------------------------------------
# 6. DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 70)
print("DISTRIBUTION STATISTICS")
print("=" * 70)

print(
    distribution_df.round(3).to_string(index=False)
)

print("\n" + "=" * 70)
print("OUTLIER SENSITIVITY ANALYSIS")
print("=" * 70)

print(
    outlier_df.round(3).to_string(index=False)
)

print("\nAnalysis completed successfully.")

print(f"\nExcel output: {excel_path}")
print(f"Histograms: {FIGURE_DIR}")
