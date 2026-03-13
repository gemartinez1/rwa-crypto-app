import { getAsset, getAssetHolders, getAssetActivity } from "@/lib/api";
import { TypeBadge, StandardBadge } from "@/components/Badge";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ExternalLink } from "lucide-react";

interface Props {
  params: Promise<{ asset_id: string }>;
}

function fmt(n: string | number | null | undefined, decimals = 0) {
  if (n === null || n === undefined) return "—";
  return Number(n).toLocaleString(undefined, { maximumFractionDigits: decimals });
}

function shortAddr(addr: string) {
  return `${addr.slice(0, 8)}…${addr.slice(-4)}`;
}

function timeAgo(iso: string | null | undefined) {
  if (!iso) return "—";
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

export default async function AssetDetailPage({ params }: Props) {
  const { asset_id } = await params;
  const decodedId = decodeURIComponent(asset_id);

  const [asset, holders, activity] = await Promise.all([
    getAsset(decodedId).catch(() => null),
    getAssetHolders(decodedId, 10).catch(() => null),
    getAssetActivity(decodedId, 20).catch(() => null),
  ]);

  if (!asset) notFound();

  const supplyPct = asset.supply_current && asset.supply_max
    ? (Number(asset.supply_current) / Number(asset.supply_max)) * 100
    : null;

  return (
    <div className="space-y-6">
      {/* Breadcrumb */}
      <Link href="/assets" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700">
        <ArrowLeft size={14} /> Back to Assets
      </Link>

      {/* Header */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <div className="flex items-center gap-3 flex-wrap">
              <h1 className="text-3xl font-bold text-gray-900">{asset.symbol ?? "—"}</h1>
              <TypeBadge type={asset.asset_type} />
              <StandardBadge standard={asset.standard} />
            </div>
            {asset.asset_name && (
              <p className="text-gray-500 mt-1">{asset.asset_name}</p>
            )}
            <p className="text-xs font-mono text-gray-400 mt-2 break-all">{asset.asset_id}</p>
          </div>
          <div className="flex items-center gap-2">
            <span className={`text-sm font-medium px-2 py-1 rounded ${
              asset.status === "active" ? "bg-green-100 text-green-700" : "bg-gray-100 text-gray-500"
            }`}>
              {asset.status}
            </span>
          </div>
        </div>

        {/* Metrics grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6 pt-6 border-t border-gray-100">
          <div>
            <p className="text-xs text-gray-400">Current Supply</p>
            <p className="text-lg font-semibold text-gray-900 mt-0.5">{fmt(asset.supply_current)}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Max Supply</p>
            <p className="text-lg font-semibold text-gray-900 mt-0.5">{fmt(asset.supply_max)}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Holders</p>
            <p className="text-lg font-semibold text-gray-900 mt-0.5">{fmt(asset.holder_count)}</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">Transfers (30d)</p>
            <p className="text-lg font-semibold text-gray-900 mt-0.5">{fmt(asset.transfer_count_30d)}</p>
          </div>
        </div>

        {/* Supply bar */}
        {supplyPct !== null && (
          <div className="mt-4">
            <div className="flex justify-between text-xs text-gray-400 mb-1">
              <span>Supply minted</span>
              <span>{supplyPct.toFixed(1)}%</span>
            </div>
            <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
              <div className="h-2 bg-gray-800 rounded-full" style={{ width: `${supplyPct}%` }} />
            </div>
          </div>
        )}

        {/* Meta */}
        <div className="grid grid-cols-2 gap-x-6 gap-y-2 mt-6 pt-6 border-t border-gray-100 text-sm">
          <div className="text-gray-400">Confidence</div>
          <div className={`font-medium ${
            asset.classification_score >= 75 ? "text-green-600" :
            asset.classification_score >= 50 ? "text-yellow-600" : "text-gray-400"
          }`}>
            {asset.classification_score}%
          </div>
          <div className="text-gray-400">First seen</div>
          <div className="text-gray-700">{new Date(asset.first_seen_at).toLocaleDateString()}</div>
          <div className="text-gray-400">Last indexed</div>
          <div className="text-gray-700">{timeAgo(asset.last_indexed_at)}</div>
        </div>
      </div>

      {/* Holders + Activity */}
      <div className="grid md:grid-cols-2 gap-6">

        {/* Top Holders */}
        <div>
          <h2 className="text-base font-semibold text-gray-700 mb-3">
            Top Holders
            {holders && <span className="text-gray-400 font-normal ml-2 text-sm">({holders.total.toLocaleString()} total)</span>}
          </h2>
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            {!holders || holders.items.length === 0 ? (
              <p className="text-gray-400 text-sm p-4">No holder data yet.</p>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-gray-50 border-b border-gray-100">
                  <tr>
                    <th className="text-left px-4 py-2.5 text-xs font-medium text-gray-500">Address</th>
                    <th className="text-right px-4 py-2.5 text-xs font-medium text-gray-500">Balance</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {holders.items.map((h) => (
                    <tr key={h.id} className="hover:bg-gray-50">
                      <td className="px-4 py-2.5 font-mono text-xs text-gray-600">
                        {shortAddr(h.address)}
                      </td>
                      <td className="px-4 py-2.5 text-right text-gray-700">
                        {fmt(h.balance, 2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>

        {/* Recent Activity */}
        <div>
          <h2 className="text-base font-semibold text-gray-700 mb-3">
            Recent Activity
            {activity && <span className="text-gray-400 font-normal ml-2 text-sm">({activity.total.toLocaleString()} total)</span>}
          </h2>
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            {!activity || activity.items.length === 0 ? (
              <p className="text-gray-400 text-sm p-4">No activity yet.</p>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-gray-50 border-b border-gray-100">
                  <tr>
                    <th className="text-left px-4 py-2.5 text-xs font-medium text-gray-500">Type</th>
                    <th className="text-left px-4 py-2.5 text-xs font-medium text-gray-500">From → To</th>
                    <th className="text-right px-4 py-2.5 text-xs font-medium text-gray-500">Amount</th>
                    <th className="text-right px-4 py-2.5 text-xs font-medium text-gray-500">When</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {activity.items.map((e) => (
                    <tr key={e.id} className="hover:bg-gray-50">
                      <td className="px-4 py-2.5">
                        <span className={`text-xs font-medium px-1.5 py-0.5 rounded ${
                          e.event_type === "transfer"
                            ? "bg-blue-50 text-blue-600"
                            : "bg-gray-100 text-gray-500"
                        }`}>
                          {e.event_type}
                        </span>
                      </td>
                      <td className="px-4 py-2.5 font-mono text-xs text-gray-500">
                        {shortAddr(e.from_address ?? "?")} → {shortAddr(e.to_address ?? "?")}
                      </td>
                      <td className="px-4 py-2.5 text-right text-gray-700">{fmt(e.amount, 2)}</td>
                      <td className="px-4 py-2.5 text-right text-gray-400 text-xs">{timeAgo(e.occurred_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
