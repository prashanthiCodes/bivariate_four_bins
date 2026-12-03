import math
import json
import pandas as pd
from pathlib import Path
def clean_json_values(value):
    if isinstance(value, dict):
        return {
            key: clean_json_values(item)
            for key, item in value.items()
        }

    if isinstance(value, list):
        return [clean_json_values(item) for item in value]

    if hasattr(value, "item"):
        value = value.item()

    if value is None:
        return None

    if isinstance(value, float) and not math.isfinite(value):
        return None

    return value

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "frontend" / "public" / "data"
    / "chicago_housing_tracts.geojson"
)

OUTPUT_FILE = (
    ROOT / "frontend" / "public" / "data"
    / "chicago_housing_tracts_categorized.geojson"
)

VARIABLES = {
    "SFH": ("SFH_Price_2024", "SFH_Price_2029"),
    "TWOFOUR": ("TWOFOUR_Price_2024", "TWOFOUR_Price_2029"),
    "INCOME": ("HH_Med_Inc_E_2024", "HH_Med_Inc_E_2029"),
}

CATEGORY_LABELS = [
    "1 - Lowest",
    "2 - Lower-middle",
    "3 - Upper-middle",
    "4 - Highest",
]

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    geo_data = json.load(file)

properties = pd.json_normalize(
    [feature["properties"] for feature in geo_data["features"]]
)

for prefix, (col_2024, col_2029) in VARIABLES.items():
    baseline = pd.to_numeric(properties[col_2024], errors="coerce")
    comparison = pd.to_numeric(properties[col_2029], errors="coerce")

    thresholds = baseline.dropna().quantile(
        [0.25, 0.50, 0.75]
    ).tolist()

    bins = [-float("inf")] + thresholds + [float("inf")]

    categories_2024 = pd.cut(
        baseline,
        bins=bins,
        labels=CATEGORY_LABELS,
        include_lowest=True,
    )

    categories_2029 = pd.cut(
        comparison,
        bins=bins,
        labels=CATEGORY_LABELS,
        include_lowest=True,
    )

    for year, categories in [
        ("2024", categories_2024),
        ("2029", categories_2029),
    ]:
        properties[f"{prefix}_Category_{year}"] = (
            categories.astype("object").where(categories.notna(), None)
        )

    movements = []

    for old, new in zip(categories_2024, categories_2029):
        if pd.isna(old) or pd.isna(new):
            movements.append("Missing data")
        else:
            difference = CATEGORY_LABELS.index(new) - CATEGORY_LABELS.index(old)

            if difference == 0:
                movements.append("No category change")
            elif difference > 0:
                movements.append(f"Up {difference} category level(s)")
            else:
                movements.append(f"Down {abs(difference)} category level(s)")

    properties[f"{prefix}_Category_Movement"] = movements

    print(f"\n{prefix} thresholds:")
    for value in thresholds:
        print(f"  ${value:,.2f}")

for index, feature in enumerate(geo_data["features"]):
    feature["properties"].update(
        properties.iloc[index].to_dict()
    )

geo_data = clean_json_values(geo_data)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(geo_data, file, allow_nan=False)

print("\nCategorized GeoJSON created successfully.")
print(f"Output: {OUTPUT_FILE}")
print(f"Total tract features: {len(geo_data['features'])}")