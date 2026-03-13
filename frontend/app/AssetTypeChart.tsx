"use client";

import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from "recharts";

const COLORS: Record<string, string> = {
  real_estate: "#3b82f6",
  treasury:    "#22c55e",
  stablecoin:  "#a855f7",
  commodity:   "#eab308",
  fund:        "#6366f1",
  other:       "#9ca3af",
};

interface Props {
  data: Record<string, number>;
}

export function AssetTypeChart({ data }: Props) {
  const chartData = Object.entries(data).map(([name, value]) => ({ name, value }));

  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="45%"
          innerRadius={55}
          outerRadius={85}
          paddingAngle={3}
          dataKey="value"
        >
          {chartData.map((entry) => (
            <Cell key={entry.name} fill={COLORS[entry.name] ?? COLORS.other} />
          ))}
        </Pie>
        <Tooltip
          formatter={(value, name) => [value, String(name).replace(/_/g, " ")]}
        />
        <Legend
          formatter={(value) => value.replace(/_/g, " ")}
          iconType="circle"
          iconSize={8}
          wrapperStyle={{ fontSize: 12 }}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}
