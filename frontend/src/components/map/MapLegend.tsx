

"use client";

import {
  BIVARIATE_COLORS,
  GENTRIFICATION_COLORS,
  GENTRIFICATION_CHANGE_LABELS,
  GENTRIFICATION_INDEX_LABELS,
} from "@/src/lib/map-config";

type MapLegendProps = {
  mode: "sfh" | "twofour" | "gentrification";
};

const BIN_LABELS = ["Low", "Medium", "High", "Very High"];

export default function MapLegend({ mode }: MapLegendProps) {
  const isGentrification = mode === "gentrification";

  const colors = isGentrification
    ? GENTRIFICATION_COLORS
    : BIVARIATE_COLORS;

  const columns = isGentrification
    ? [...GENTRIFICATION_INDEX_LABELS]
    : BIN_LABELS;

  const rows = isGentrification
    ? [...GENTRIFICATION_CHANGE_LABELS].reverse()
    : [...BIN_LABELS].reverse();

  const displayColors = [...colors].reverse();

  return (
    <section className="rounded-xl border border-gray-200 bg-white p-4">
      <h3 className="mb-5 text-sm font-semibold text-gray-900">
        {isGentrification
          ? "Gentrification Typology"
          : "Bivariate Categorization"}
      </h3>

      <p className="mb-3 text-center text-xs font-medium text-gray-600">
        {isGentrification
          ? "2024 Index Category →"
          : "Housing Price →"}
      </p>

      <div
        className="grid items-center gap-x-2 gap-y-2"
        style={{
          gridTemplateColumns:
            "16px 18px 68px repeat(4, minmax(0, 1fr))",
        }}
      >
        <div />
        <div />
        <div />

        {columns.map((column) => (
          <div
            key={column}
            className="flex min-h-9 items-end justify-center text-center text-[10px] leading-tight text-gray-600"
          >
            {column}
          </div>
        ))}

        <div
          className="flex items-center justify-center text-base font-semibold text-gray-500"
          style={{ gridRow: "2 / span 4" }}
        >
          ↓
        </div>

        <div
          className="flex items-center justify-center text-[10px] font-medium text-gray-600"
          style={{
            gridRow: "2 / span 4",
            writingMode: "vertical-rl",
            transform: "rotate(180deg)",
          }}
        >
          {isGentrification
            ? "Change Category"
            : "Median Household Income"}
        </div>

        {rows.map((row, rowIndex) => (
          <>
            <div
              key={`label-${row}`}
              className="flex min-h-9 items-center pr-1 text-[10px] leading-tight text-gray-600"
            >
              {row}
            </div>

            {displayColors[rowIndex].map((color, columnIndex) => (
              <div
                key={`${rowIndex}-${columnIndex}`}
                className="h-5 w-full rounded-sm"
                style={{ backgroundColor: color }}
                title={`${row} × ${columns[columnIndex]}`}
              />
            ))}
          </>
        ))}
      </div>
    </section>
  );
}
