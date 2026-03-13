import { getRankings } from "@/lib/api";
import { TypeBadge } from "@/components/Badge";
import Link from "next/link";
import { Trophy, TrendingUp, Zap, Building2 } from "lucide-react";
import type { RankedAsset, RankedIssuer } from "@/lib/api";

function AssetTable({
  title,
  icon,
  items,
  metric,
  metricLabel,
}: {
  title: string;
  icon: React.ReactNode;
  items: RankedAsset[];
  metric: (a: RankedAsset) => string;
  metricLabel: string;
}) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 flex items-center gap-2">
        <span className="text-gray-500">{icon}</span>
        <h2 className="font-semibold text-gray-800 text-sm">{title}</h2>
      </div>
      <table className="w-full text-sm">
        <thead className="bg-gray-50">
          <tr>
            <th className="text-left px-4 py-2 font-medium text-gray-400 text-xs w-8">#</th>
            <th className="text-left px-4 py-2 font-medium text-gray-400 text-xs">Asset</th>
            <th className="text-right px-4 py-2 font-medium text-gray-400 text-xs">{metricLabel}</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-50">
          {items.map((asset, i) => (
            <tr key={asset.asset_id} className="hover:bg-gray-50 transition-colors">
              <td className="px-4 py-2.5 text-gray-300 font-mono text-xs">{i + 1}</td>
              <td className="px-4 py-2.5">
                <Link
                  href={`/assets/${encodeURIComponent(asset.asset_id)}`}
                  className="hover:underline"
                >
                  <span className="font-medium text-gray-900">{asset.symbol ?? "—"}</span>
                  {asset.asset_name && (
                    <span className="block text-xs text-gray-400 truncate max-w-[160px]">
                      {asset.asset_name}
                    </span>
                  )}
                </Link>
              </td>
              <td className="px-4 py-2.5 text-right">
                <div className="font-medium text-gray-800">{metric(asset)}</div>
                <TypeBadge type={asset.asset_type} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function IssuerTable({ items }: { items: RankedIssuer[] }) {
  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 border-b border-gray-100 flex items-center gap-2">
        <span className="text-gray-500"><Building2 size={16} /></span>
        <h2 className="font-semibold text-gray-800 text-sm">Top Issuers</h2>
      </div>
      <table className="w-full text-sm">
        <thead className="bg-gray-50">
          <tr>
            <th className="text-left px-4 py-2 font-medium text-gray-400 text-xs w-8">#</th>
            <th className="text-left px-4 py-2 font-medium text-gray-400 text-xs">Issuer</th>
            <th className="text-right px-4 py-2 font-medium text-gray-400 text-xs">Assets</th>
            <th className="text-right px-4 py-2 font-medium text-gray-400 text-xs">Total Holders</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-50">
          {items.map((issuer, i) => (
            <tr key={issuer.id} className="hover:bg-gray-50 transition-colors">
              <td className="px-4 py-2.5 text-gray-300 font-mono text-xs">{i + 1}</td>
              <td className="px-4 py-2.5">
                <Link href={`/issuers/${issuer.id}`} className="hover:underline">
                  <span className="font-medium text-gray-900">
                    {issuer.display_name ?? "Unknown"}
                  </span>
                  {issuer.domain && (
                    <span className="block text-xs text-gray-400">{issuer.domain}</span>
                  )}
                </Link>
                {issuer.verified && (
                  <span className="inline-block mt-0.5 text-xs text-green-600 font-medium">✓ verified</span>
                )}
              </td>
              <td className="px-4 py-2.5 text-right font-medium text-gray-700">
                {issuer.asset_count}
              </td>
              <td className="px-4 py-2.5 text-right font-medium text-gray-700">
                {issuer.total_holders.toLocaleString()}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function RankingsPage() {
  const data = await getRankings().catch(() => null);

  if (!data) {
    return (
      <div className="text-center py-24 text-gray-400">
        <p className="text-lg">Could not load rankings.</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Rankings</h1>
        <p className="text-gray-500 mt-1 text-sm">Top XRPL tokenized asset leaderboards</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <AssetTable
          title="Top Assets by Holders"
          icon={<Trophy size={16} />}
          items={data.top_assets}
          metric={(a) => a.holder_count.toLocaleString()}
          metricLabel="Holders"
        />

        <IssuerTable items={data.top_issuers} />

        <AssetTable
          title="Fastest Growing"
          icon={<TrendingUp size={16} />}
          items={data.fastest_growing}
          metric={(a) => `${a.transfer_count_30d.toLocaleString()} tx`}
          metricLabel="Transfers 30d"
        />

        <AssetTable
          title="Most Active Tokens"
          icon={<Zap size={16} />}
          items={data.most_active}
          metric={(a) =>
            a.holder_count > 0
              ? `${(a.transfer_count_30d / a.holder_count).toFixed(1)}x`
              : "—"
          }
          metricLabel="Tx / Holder"
        />
      </div>
    </div>
  );
}
