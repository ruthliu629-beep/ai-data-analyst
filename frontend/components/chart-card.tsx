"use client";

import dynamic from "next/dynamic";

import type { ChartPayload } from "@/lib/types";

const ReactECharts = dynamic(() => import("echarts-for-react"), {
  ssr: false,
});

type ChartCardProps = {
  chart: ChartPayload;
};

export function ChartCard({ chart }: ChartCardProps) {
  const option = {
    tooltip: {
      trigger: "axis",
    },
    grid: {
      left: 20,
      right: 20,
      top: 40,
      bottom: 20,
      containLabel: true,
    },
    xAxis: {
      type: "category",
      data: chart.x,
      axisLabel: {
        color: "#4b5563",
      },
    },
    yAxis: {
      type: "value",
      axisLabel: {
        color: "#4b5563",
      },
      splitLine: {
        lineStyle: {
          color: "#e5e7eb",
        },
      },
    },
    series: chart.y.map((series) => ({
      name: series.label,
      type: chart.chart_type === "line" ? "line" : "bar",
      data: series.data,
      smooth: chart.chart_type === "line",
      barMaxWidth: 32,
      itemStyle: {
        color: chart.chart_type === "line" ? "#0f766e" : "#f97316",
      },
      lineStyle: {
        width: 3,
        color: "#0f766e",
      },
      areaStyle:
        chart.chart_type === "line"
          ? {
              color: "rgba(15, 118, 110, 0.12)",
            }
          : undefined,
    })),
  };

  return (
    <div className="rounded-3xl border border-stone-200 bg-white p-5 shadow-[0_18px_50px_rgba(28,25,23,0.08)]">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium uppercase tracking-[0.24em] text-stone-400">
            Chart
          </p>
          <h3 className="text-lg font-semibold text-stone-900">{chart.title}</h3>
        </div>
        <span className="rounded-full bg-stone-100 px-3 py-1 text-xs font-semibold uppercase tracking-[0.16em] text-stone-500">
          {chart.chart_type}
        </span>
      </div>
      <ReactECharts option={option} style={{ height: 320 }} />
    </div>
  );
}
