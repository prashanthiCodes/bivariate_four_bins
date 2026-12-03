export const CATEGORY_LABELS = [
  "1 - Lowest",
  "2 - Lower-middle",
  "3 - Upper-middle",
  "4 - Highest",
] as const;

// Housing bivariate palette
// Rows: Median household income (low to high)
// Columns: Housing price (low to high)
export const BIVARIATE_COLORS: string[][] = [
  ["#244B78", "#527DA8", "#9BBAD5", "#DCE8F2"],
  ["#38533D", "#648F52", "#A5C59A", "#C8DCC3"],
  ["#8C6A36", "#FFD76A", "#F5D9B7", "#D9C5B0"],
  ["#A52D3A", "#E16F59", "#F2C3B7", "#E8B8AD"],
];
// Gentrification palette
// Columns: 2024 index category (lowest to highest)
// Rows: Negative, No Change, Positive
export const GENTRIFICATION_COLORS = [
  ["#A52D3A", "#E16F59", "#F2C3B7", "#E8B8AD"],
  ["#8C6A36", "#FFD76A", "#F5D9B7", "#D9C5B0"],
  ["#38533D", "#648F52", "#A5C59A", "#C8DCC3"],
];

export const GENTRIFICATION_CHANGE_LABELS = [
  "Negative Change",
  "No Change",
  "Positive Change",
] as const;

export const GENTRIFICATION_INDEX_LABELS = [
  "Extreme Poverty",
  "Poverty",
  "Middle Class",
  "Upper Class",
] as const;

export const MAP_MODES = [
  {
    id: "sfh",
    label: "Single-Family Housing",
    description: "Housing price × Median household income",
  },
  {
    id: "twofour",
    label: "Two-to-Four-Unit Housing",
    description: "Housing price × Median household income",
  },
  {
    id: "gentrification",
    label: "Gentrification",
    description: "2024 index category × Change category",
  },
] as const;