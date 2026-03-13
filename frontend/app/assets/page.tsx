import { getAssets } from "@/lib/api";
import { TypeBadge, StandardBadge } from "@/components/Badge";
import Link from "next/link";
import { AssetFilters } from "./AssetFilters";

interface Props {
  searchParams: Promise<{ chain?: string; asset_type?: string; standard?: string; offset?: string }>;
}

const ASSET_TYPES = ["real_estate", "treasury", "stablecoin", "commodity", "fund", "other"];
const STANDARDS   = ["trust_line_token", "mpt", "erc20"];
const LIMIT = 20;

export default async function AssetsPage({ searchParams }: Props) {
  const params = await searchParams;
  const offset = Number(params.offset ?? 0);

  const data = await getAssets({
    chain:      params.chain,
    asset_type: params.asset_type,
    standard:   params.standard,
    limit:      LIMIT,
    offset,
  }).catch(() => null);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Assets</h1>
        <p className="text-gray-500 mt-1 text-sm">
          {data ? `${data.total.toLocaleString()} tokenized assets` : ""}
        </p>
      </div>

      <AssetFilters
        assetTypes={ASSET_TYPES}
        standards={STANDARDS}
        current={params}
      />

      {!data ? (
        <p className="text-gray-400 py-12 text-center">Could not load assets.</p>
      ) : data.items.length === 0 ? (
        <p className="text-gray-400 py-12 text-center">No assets found for this filter.</p>
      ) : (
        <>
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Asset</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Type</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-500">Standard</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-500">Supply</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-500">Holders</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-500">Transfers 30d</th>
                  <th className="text-right px-4 py-3 font-medium text-gray-500">Confidence</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {data.items.map((asset) => (
                  <tr key={asset.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-4 py-3">
                      <Link
                        href={`/assets/${encodeURIComponent(asset.asset_id)}`}
                        className="hover:underline"
                      >
                        <span className="font-semibold text-gray-900">
                          {asset.symbol ?? "—"}
                        </span>
                        {asset.asset_name && (
                          <span className="block text-xs text-gray-400 mt-0.5 truncate max-w-[200px]">
                            {asset.asset_name}
                          </span>
                        )}
                      </Link>
                    </td>
                    <td className="px-4 py-3"><TypeBadge type={asset.asset_type} /></td>
                    <td className="px-4 py-3"><StandardBadge standard={asset.standard} /></td>
                    <td className="px-4 py-3 text-right text-gray-700">
                      {asset.supply_current
                        ? Number(asset.supply_current).toLocaleString(undefined, { maximumFractionDigits: 0 })
                        : "—"}
                    </td>
                    <td className="px-4 py-3 text-right text-gray-700">
                      {asset.holder_count.toLocaleString()}
                    </td>
                    <td className="px-4 py-3 text-right text-gray-700">
                      {asset.transfer_count_30d.toLocaleString()}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <span className={`text-xs font-medium ${
                        asset.classification_score >= 75 ? "text-green-600" :
                        asset.classification_score >= 50 ? "text-yellow-600" : "text-gray-400"
                      }`}>
                        {asset.classification_score}%
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between text-sm text-gray-500">
            <span>
              {offset + 1}–{Math.min(offset + LIMIT, data.total)} of {data.total.toLocaleString()}
            </span>
            <div className="flex gap-2">
              {offset > 0 && (
                <Link
                  href={`/assets?${new URLSearchParams({ ...params, offset: String(offset - LIMIT) })}`}
                  className="px-3 py-1.5 rounded border border-gray-200 hover:bg-gray-50"
                >
                  ← Prev
                </Link>
              )}
              {offset + LIMIT < data.total && (
                <Link
                  href={`/assets?${new URLSearchParams({ ...params, offset: String(offset + LIMIT) })}`}
                  className="px-3 py-1.5 rounded border border-gray-200 hover:bg-gray-50"
                >
                  Next →
                </Link>
              )}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
