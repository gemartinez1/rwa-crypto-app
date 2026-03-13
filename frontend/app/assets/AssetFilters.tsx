"use client";

import { useRouter, useSearchParams } from "next/navigation";

interface Props {
  assetTypes: string[];
  standards: string[];
  current: { chain?: string; asset_type?: string; standard?: string };
}

export function AssetFilters({ assetTypes, standards, current }: Props) {
  const router = useRouter();

  function update(key: string, value: string) {
    const params = new URLSearchParams();
    if (current.chain)      params.set("chain",      current.chain);
    if (current.asset_type) params.set("asset_type", current.asset_type);
    if (current.standard)   params.set("standard",   current.standard);
    if (value) params.set(key, value);
    else       params.delete(key);
    params.delete("offset");
    router.push(`/assets?${params.toString()}`);
  }

  const selClass = (active: boolean) =>
    `px-3 py-1.5 rounded-full text-xs font-medium border transition-colors cursor-pointer ${
      active
        ? "bg-gray-900 text-white border-gray-900"
        : "bg-white text-gray-600 border-gray-200 hover:border-gray-400"
    }`;

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap gap-2 items-center">
        <span className="text-xs text-gray-400 uppercase tracking-wide w-16">Type</span>
        <button className={selClass(!current.asset_type)} onClick={() => update("asset_type", "")}>
          All
        </button>
        {assetTypes.map((t) => (
          <button
            key={t}
            className={selClass(current.asset_type === t)}
            onClick={() => update("asset_type", t)}
          >
            {t.replace(/_/g, " ")}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-2 items-center">
        <span className="text-xs text-gray-400 uppercase tracking-wide w-16">Standard</span>
        <button className={selClass(!current.standard)} onClick={() => update("standard", "")}>
          All
        </button>
        {standards.map((s) => (
          <button
            key={s}
            className={selClass(current.standard === s)}
            onClick={() => update("standard", s)}
          >
            {s}
          </button>
        ))}
      </div>
    </div>
  );
}
