const TYPE_COLORS: Record<string, string> = {
  real_estate: "bg-blue-100 text-blue-800",
  treasury:    "bg-green-100 text-green-800",
  stablecoin:  "bg-purple-100 text-purple-800",
  commodity:   "bg-yellow-100 text-yellow-800",
  fund:        "bg-indigo-100 text-indigo-800",
  other:       "bg-gray-100 text-gray-600",
};

const STANDARD_COLORS: Record<string, string> = {
  trust_line_token: "bg-sky-100 text-sky-700",
  mpt:              "bg-orange-100 text-orange-700",
  erc20:            "bg-pink-100 text-pink-700",
};

export function TypeBadge({ type }: { type: string }) {
  const cls = TYPE_COLORS[type] ?? TYPE_COLORS.other;
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${cls}`}>
      {type.replace(/_/g, " ")}
    </span>
  );
}

export function StandardBadge({ standard }: { standard: string }) {
  const cls = STANDARD_COLORS[standard] ?? "bg-gray-100 text-gray-600";
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-mono ${cls}`}>
      {standard}
    </span>
  );
}

export function VerifiedBadge({ verified }: { verified: boolean }) {
  return verified ? (
    <span className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-emerald-100 text-emerald-700">
      verified
    </span>
  ) : null;
}
