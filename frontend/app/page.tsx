
"use client";

import { useState } from "react";
import ChicagoMap from "@/src/components/map/ChicagoMap";
import MapLegend from "@/src/components/map/MapLegend";

const ANALYSES = [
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
    description: "2024 Index Category × Change Category",
  },
] as const;

type AnalysisMode = (typeof ANALYSES)[number]["id"];

export default function Home() {
  const [mode, setMode] = useState<AnalysisMode>("sfh");

  const selectedAnalysis = ANALYSES.find(
    (analysis) => analysis.id === mode
  )!;

  return (
    <main className="flex h-screen flex-col bg-gray-50">
      <header className="flex h-16 shrink-0 items-center border-b border-gray-200 bg-white px-6">
        <div>
          <h1 className="text-lg font-semibold text-gray-900">
            Chicago Housing Analysis
          </h1>
          <p className="text-xs text-gray-500">
            Housing prices, household income, and neighborhood change
          </p>
        </div>
      </header>

      <div className="flex min-h-0 flex-1">
        <aside className="w-80 shrink-0 space-y-5 overflow-y-auto border-r border-gray-200 bg-white p-5">
          <section>
            <h2 className="mb-3 text-sm font-semibold text-gray-900">
              Select Analysis
            </h2>

            <div className="space-y-2">
              {ANALYSES.map((analysis) => (
                <button
                  key={analysis.id}
                  onClick={() => setMode(analysis.id)}
                  className={`w-full rounded-lg border p-3 text-left transition ${
                    mode === analysis.id
                      ? "border-gray-900 bg-gray-100"
                      : "border-gray-200 hover:bg-gray-50"
                  }`}
                >
                  <span className="block text-sm font-medium text-gray-900">
                    {analysis.label}
                  </span>
                  <span className="mt-1 block text-xs text-gray-500">
                    {analysis.description}
                  </span>
                </button>
              ))}
            </div>
          </section>

          <div className="border-t border-gray-200" />

          <MapLegend mode={mode} />
        </aside>

        <section className="min-w-0 flex-1 p-4">
          <div className="h-full overflow-hidden rounded-xl border border-gray-200 bg-white shadow-sm">
            <ChicagoMap mode={mode} />
          </div>
        </section>
      </div>
    </main>
  );
}