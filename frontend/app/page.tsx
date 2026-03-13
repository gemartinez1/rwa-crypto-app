import { getMarketOverview } from "@/lib/api";
import { StatCard } from "@/components/StatCard";
import { TypeBadge } from "@/components/Badge";
import Link from "next/link";
import { BarChart3, Building2, Users, ArrowRightLeft } from "lucide-react";
import { AssetTypeChart } from "./AssetTypeChart";

export default async function OverviewPage() {
  const overview = await getMarketOverview().catch(() => null);

  if (!overview) {
    return (
      <div className="text-center py-24 text-gray-400">
        <p className="text-lg">Cannot reach API at localhost:8000</p>
        <p className="text-sm mt-2">Start the backend and refresh.</p>
      </div>
    );
  }

  const fmt = (n: number) => n.toLocaleString();

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Market Overview</h1>
        <p className="text-gray-500 mt-1 text-sm">
          Tokenized real-world assets indexed on XRPL
        </p>
      </div>

      {/* KPI cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          label="Total Assets"
          value={fmt(overview.total_assets)}
          icon={<BarChart3 size={20} />}
        />
        <StatCard
          label="Issuers"
          value={fmt(overview.total_issuers)}
          icon={<Building2 size={20} />}
        />
        <StatCard
          label="Total Holders"
          value={fmt(overview.total_holders)}
          icon={<Users size={20} />}
        />
        <StatCard
          label="Transfers (30d)"
          value={fmt(overview.total_transfers_30d)}
          icon={<ArrowRightLeft size={20} />}
        />
      </div>

      {/* By chain */}
      <div>
        <h2 className="text-base font-semibold text-gray-700 mb-3">By Chain</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {overview.by_chain.map((c) => (
            <div key={c.chain} className="bg-white rounded-xl border border-gray-200 p-4">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-xs font-mono font-bold uppercase bg-gray-900 text-white px-2 py-0.5 rounded">
                  {c.chain}
                </span>
              </div>
              <dl className="grid grid-cols-2 gap-y-2 text-sm">
                <dt className="text-gray-500">Assets</dt>
                <dd className="text-right font-medium">{fmt(c.asset_count)}</dd>
                <dt className="text-gray-500">Issuers</dt>
                <dd className="text-right font-medium">{fmt(c.issuer_count)}</dd>
                <dt className="text-gray-500">Holders</dt>
                <dd className="text-right font-medium">{fmt(c.total_holders)}</dd>
                <dt className="text-gray-500">Transfers 30d</dt>
                <dd className="text-right font-medium">{fmt(c.total_transfers_30d)}</dd>
              </dl>
            </div>
          ))}
        </div>
      </div>

      {/* By asset type */}
      <div className="grid md:grid-cols-2 gap-6">
        <div>
          <h2 className="text-base font-semibold text-gray-700 mb-3">By Asset Type</h2>
          <div className="bg-white rounded-xl border border-gray-200 divide-y divide-gray-100">
            {Object.entries(overview.by_asset_type)
              .sort(([, a], [, b]) => b - a)
              .map(([type, count]) => (
                <div key={type} className="flex items-center justify-between px-4 py-3">
                  <TypeBadge type={type} />
                  <div className="flex items-center gap-3">
                    <div className="w-24 bg-gray-100 rounded-full h-1.5 overflow-hidden">
                      <div
                        className="bg-gray-800 h-1.5 rounded-full"
                        style={{ width: `${(count / overview.total_assets) * 100}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium text-gray-700 w-6 text-right">{count}</span>
                  </div>
                </div>
              ))}
          </div>
        </div>

        <div>
          <h2 className="text-base font-semibold text-gray-700 mb-3">Distribution</h2>
          <div className="bg-white rounded-xl border border-gray-200 p-4 h-[264px]">
            <AssetTypeChart data={overview.by_asset_type} />
          </div>
        </div>
      </div>

      {/* Quick links */}
      <div className="flex gap-4">
        <Link
          href="/assets"
          className="inline-flex items-center gap-2 px-4 py-2 bg-gray-900 text-white text-sm rounded-lg hover:bg-gray-700 transition-colors"
        >
          Browse Assets →
        </Link>
        <Link
          href="/issuers"
          className="inline-flex items-center gap-2 px-4 py-2 border border-gray-200 text-gray-700 text-sm rounded-lg hover:bg-gray-50 transition-colors"
        >
          Browse Issuers →
        </Link>
      </div>
    </div>
  );
}
