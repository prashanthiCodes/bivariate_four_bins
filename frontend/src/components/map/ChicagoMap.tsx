



"use client";

import { useEffect, useRef } from "react";
import {
  Map,
  NavigationControl,
  Popup,
  setWorkerUrl,
} from "maplibre-gl";

import {
  BIVARIATE_COLORS,
  GENTRIFICATION_COLORS,
  CATEGORY_LABELS,
  GENTRIFICATION_INDEX_LABELS,
} from "@/src/lib/map-config";

type AnalysisMode = "sfh" | "twofour" | "gentrification";

type ChicagoMapProps = {
  mode: AnalysisMode;
};

type TractProperties = Record<string, unknown>;

setWorkerUrl(
  new URL(
    "maplibre-gl/dist/maplibre-gl-worker.mjs",
    import.meta.url
  ).toString()
);

function formatCurrency(value: unknown): string {
  const number = Number(value);

  if (
    value === null ||
    value === undefined ||
    value === "" ||
    !Number.isFinite(number)
  ) {
    return "Not available";
  }

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(number);
}

function formatPercent(value: unknown): string {
  const number = Number(value);

  if (
    value === null ||
    value === undefined ||
    value === "" ||
    !Number.isFinite(number)
  ) {
    return "Not available";
  }

  const sign = number > 0 ? "+" : "";

  return `${sign}${number.toFixed(1)}%`;
}

function displayValue(value: unknown): string {
  return value === null || value === undefined || value === ""
    ? "Not available"
    : String(value);
}

function formatCategory(value: unknown): string {
  const category = displayValue(value).replace(/^\d+\s*-\s*/, "");

  const labels: Record<string, string> = {
    Lowest: "Low",
    "Lower-middle": "Medium",
    "Upper-middle": "High",
    Highest: "Very High",
  };

  return labels[category] ?? category;
}

function createPopupContent(
  properties: TractProperties,
  mode: AnalysisMode
): HTMLElement {
  const container = document.createElement("div");

  container.style.fontFamily = "Arial, sans-serif";
  container.style.minWidth = "245px";
  container.style.color = "#1f2937";

  const heading = document.createElement("div");

  heading.textContent = `Census Tract ${displayValue(properties.GEOID)}`;
  heading.style.fontWeight = "700";
  heading.style.fontSize = "14px";
  heading.style.marginBottom = "10px";

  container.appendChild(heading);

  function addSection(title: string) {
    const section = document.createElement("div");

    section.textContent = title;
    section.style.fontWeight = "700";
    section.style.fontSize = "12px";
    section.style.marginTop = "10px";
    section.style.marginBottom = "6px";
    section.style.color = "#374151";

    container.appendChild(section);
  }

  function addRow(
    label: string,
    value: unknown,
    format: "currency" | "percent" | "category" | "text" = "text"
  ) {
    const row = document.createElement("div");

    row.style.display = "flex";
    row.style.justifyContent = "space-between";
    row.style.alignItems = "flex-start";
    row.style.gap = "12px";
    row.style.fontSize = "12px";
    row.style.marginBottom = "5px";

    const labelElement = document.createElement("span");

    labelElement.textContent = label;
    labelElement.style.color = "#6b7280";

    const valueElement = document.createElement("span");

    if (format === "currency") {
      valueElement.textContent = formatCurrency(value);
    } else if (format === "percent") {
      valueElement.textContent = formatPercent(value);
    } else if (format === "category") {
      valueElement.textContent = formatCategory(value);
    } else {
      valueElement.textContent = displayValue(value);
    }

    valueElement.style.fontWeight = "600";
    valueElement.style.textAlign = "right";

    row.append(labelElement, valueElement);
    container.appendChild(row);
  }

  addRow("Neighborhood", properties.Community_Area);

  if (mode === "gentrification") {
    addSection("Gentrification Analysis");

    addRow("2024 Index Category", properties["Index Category 2024"]);
    addRow("Change Score", properties["Change Score"]);
    addRow("Typology", properties.Typology);
  } else {
    const prefix = mode === "sfh" ? "SFH" : "TWOFOUR";

    const title =
      mode === "sfh"
        ? "Single-Family Housing"
        : "Two-to-Four-Unit Housing";

    addSection(title);

    addRow(
      "2024 House Price",
      properties[`${prefix}_Price_2024`],
      "currency"
    );

    addRow(
      "2029 House Price",
      properties[`${prefix}_Price_2029`],
      "currency"
    );

    addRow(
      "2024 Price Category",
      properties[`${prefix}_Category_2024`],
      "category"
    );

    addRow(
      "2029 Price Category",
      properties[`${prefix}_Category_2029`],
      "category"
    );

    addRow(
      "Price Change",
      properties[`${prefix}_Price_Change_Pct`],
      "percent"
    );

    addSection("Median Household Income");

    addRow(
      "2024 Income",
      properties.HH_Med_Inc_E_2024,
      "currency"
    );

    addRow(
      "2029 Income",
      properties.HH_Med_Inc_E_2029,
      "currency"
    );

    addRow(
      "Income Change",
      properties.HH_Med_Inc_Change_Pct,
      "percent"
    );

    addRow(
      "2024 Income Category",
      properties.INCOME_Category_2024,
      "category"
    );

    addRow(
      "2029 Income Category",
      properties.INCOME_Category_2029,
      "category"
    );
  }

  return container;
}

function buildBivariateExpression(
  priceProperty: string,
  incomeProperty: string
): any {
  const expression: any[] = ["match", ["get", incomeProperty]];

  CATEGORY_LABELS.forEach((incomeCategory, incomeIndex) => {
    const priceExpression: any[] = ["match", ["get", priceProperty]];

    CATEGORY_LABELS.forEach((priceCategory, priceIndex) => {
      priceExpression.push(
        priceCategory,
        BIVARIATE_COLORS[incomeIndex][priceIndex]
      );
    });

    priceExpression.push("rgba(0,0,0,0)");
    expression.push(incomeCategory, priceExpression);
  });

  expression.push("rgba(0,0,0,0)");

  return expression;
}

function buildGentrificationExpression(): any {
  const expression: any[] = ["match", ["get", "Typology"]];

  const changeCategories = [
    "Negative Change",
    "No Change",
    "Positive Change",
  ];

  changeCategories.forEach((changeCategory, rowIndex) => {
    GENTRIFICATION_INDEX_LABELS.forEach(
      (indexCategory, columnIndex) => {
        expression.push(
          `${changeCategory} - ${indexCategory}`,
          GENTRIFICATION_COLORS[rowIndex][columnIndex]
        );
      }
    );
  });

  expression.push("rgba(0,0,0,0)");

  return expression;
}

export default function ChicagoMap({ mode }: ChicagoMapProps) {
  const mapContainer = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!mapContainer.current) return;

    const map = new Map({
      container: mapContainer.current,
      style:
        "https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
      center: [-87.6298, 41.8781],
      zoom: 10,
    });

    const popup = new Popup({
      closeButton: false,
      closeOnClick: false,
      maxWidth: "360px",
    });

    map.addControl(new NavigationControl(), "top-right");

    map.on("load", () => {
      map.addSource("chicago-tracts", {
        type: "geojson",
        data: "/bivariate_four_bins/data/chicago_housing_tracts_categorized.geojson",
      });

      const fillColor =
        mode === "gentrification"
          ? buildGentrificationExpression()
          : buildBivariateExpression(
              mode === "sfh"
                ? "SFH_Category_2024"
                : "TWOFOUR_Category_2024",
              "INCOME_Category_2024"
            );

      map.addLayer({
        id: "tract-fills",
        type: "fill",
        source: "chicago-tracts",
        paint: {
          "fill-color": fillColor,
          "fill-opacity": 0.85,
        },
      });

      map.addLayer({
        id: "tract-boundaries",
        type: "line",
        source: "chicago-tracts",
        paint: {
          "line-color": "#ffffff",
          "line-width": 0.5,
          "line-opacity": 0.8,
        },
      });

      map.on("mouseenter", "tract-fills", () => {
        map.getCanvas().style.cursor = "pointer";
      });

      map.on("mousemove", "tract-fills", (event) => {
        const feature = event.features?.[0];

        if (!feature || !feature.properties) return;

        popup
          .setLngLat(event.lngLat)
          .setDOMContent(
            createPopupContent(
              feature.properties as TractProperties,
              mode
            )
          )
          .addTo(map);
      });

      map.on("mouseleave", "tract-fills", () => {
        map.getCanvas().style.cursor = "";
        popup.remove();
      });
    });

    return () => {
      popup.remove();
      map.remove();
    };
  }, [mode]);

  return (
    <div
      ref={mapContainer}
      className="h-full w-full"
      aria-label="Interactive map of Chicago census tracts"
    />
  );
}
