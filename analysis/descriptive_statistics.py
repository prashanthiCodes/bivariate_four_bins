
from pathlib import Path
import json

import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS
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
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. VARIABLES TO ANALYZE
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


# --------------------------------------------------
# 3. LOAD GEOJSON DATA
# --------------------------------------------------

print("\nLoading GeoJSON data...")

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    geo_data = json.load(file)

features = geo_data["features"]

properties = pd.json_normalize(
    [feature["properties"] for feature in features]
)

print(f"Total census tract records: {len(properties)}")


# --------------------------------------------------
# 4. CALCULATE DESCRIPTIVE STATISTICS
# --------------------------------------------------

results = []

for variable_name, year_columns in VARIABLES.items():

    for year, column in year_columns.items():

        if column not in properties.columns:
            raise KeyError(f"Missing column: {column}")

        values = pd.to_numeric(
            properties[column],
            errors="coerce"
        )

        valid_values = values.dropna()

        statistics = {
            "Variable": variable_name,
            "Year": year,
            "Source Column": column,
            "Total Tracts": len(values),
            "Valid Observations": valid_values.count(),
            "Missing Observations": values.isna().sum(),
            "Mean": valid_values.mean(),
            "Median": valid_values.median(),
            "Standard Deviation": valid_values.std(),
            "Variance": valid_values.var(),
            "Minimum": valid_values.min(),
            "Q1 (25%)": valid_values.quantile(0.25),
            "Q2 (50%)": valid_values.quantile(0.50),
            "Q3 (75%)": valid_values.quantile(0.75),
            "Maximum": valid_values.max(),
            "Skewness": valid_values.skew(),
            "Excess Kurtosis": valid_values.kurt(),
        }

        results.append(statistics)


# --------------------------------------------------
# 5. CREATE RESULTS TABLE
# --------------------------------------------------

results_df = pd.DataFrame(results)

numeric_columns = results_df.select_dtypes(
    include="number"
).columns

results_df[numeric_columns] = results_df[numeric_columns].round(4)


# --------------------------------------------------
# 6. EXPORT RESULTS
# --------------------------------------------------

excel_file = OUTPUT_DIR / "descriptive_statistics.xlsx"
csv_file = OUTPUT_DIR / "descriptive_statistics.csv"

results_df.to_excel(excel_file, index=False)
results_df.to_csv(csv_file, index=False)


# --------------------------------------------------
# 7. DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 70)
print("DESCRIPTIVE STATISTICS")
print("=" * 70)

print(results_df.to_string(index=False))

print("\n" + "=" * 70)
print("OUTPUT FILES CREATED")
print("=" * 70)

print(f"Excel: {excel_file}")
print(f"CSV:   {csv_file}")

print("\nAnalysis completed successfully.")
