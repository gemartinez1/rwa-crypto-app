import { getIssuer, getAssets } from "@/lib/api";
import { VerifiedBadge, TypeBadge, StandardBadge } from "@/components/Badge";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, Globe } from "lucide-react";

interface Props {
  params: Promise<{ issuer_id: string }>;
}

export default async function IssuerDetailPage({ params }: Props) {
  const { issuer_id } = await params;

  const issuer = await getIssuer(issuer_id).catch(() => null);
  if (!issuer) notFound();

  // Get assets by this issuer by fetching all assets and filtering client-side
  // (a proper /issuers/{id}/assets endpoint would be better — Phase 2)
  const allAssets = await getAssets({ limit: 200 }).catch(() => null);
  const issuerAssets = allAssets?.items.filter((a) => a.issuer_id === issuer_id) ?? [];

  return (
    <div className="space-y-6">
      <Link href="/issuers" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700">
        <ArrowLeft size={14} /> Back to Issuers
      </Link>

      {/* Issuer header */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-start justify-between flex-wrap gap-4">
          <div>
            <div className="flex items-center gap-3 flex-wrap">
              <h1 className="text-2xl font-bold text-gray-900">
                {issuer.display_name ?? shortAddr(issuer.address)}
              </h1>
              <VerifiedBadge verified={issuer.verified} />
            </div>
            {issuer.domain && (
              <a
                href={`https://${issuer.domain}`}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-sm text-blue-500 hover:underline mt-1"
              >
                <Globe size={12} /> {issuer.domain}
              </a>
            )}
            <p className="font-mono text-xs text-gray-400 mt-2 break-all">{issuer.address}</p>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-x-6 gap-y-2 mt-6 pt-6 border-t border-gray-100 text-sm">
          <div className="text-gray-400">Chain</div>
          <div className="font-mono text-xs font-medium bg-gray-900 text-white px-2 py-0.5 rounded w-fit">xrpl</div>
          <div className="text-gray-400">Tokens issued</div>
          <div className="text-gray-700 font-medium">{issuerAssets.length}</div>
          <div className="text-gray-400">Registered</div>
          <div className="text-gray-700">{new Date(issuer.created_at).toLocaleDateString()}</div>
          <div className="text-gray-400">Last updated</div>
          <div className="text-gray-700">{new Date(issuer.updated_at).toLocaleDateString()}</div>
        </div>
      </div>

      {/* Issued tokens */}
      <div>
        <h2 className="text-base font-semibold text-gray-700 mb-3">
          Issued Tokens ({issuerAssets.length})
        </h2>
        {issuerAssets.length === 0 ? (
          <p className="text-gray-400 text-sm">No tokens found for this issuer.</p>
        ) : (
          <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
            <table className="w-full text-sm">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Asset</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Type</th>
                  <th className="text-left px-4 py-3 text-xs font-medium text-gray-500">Standard</th>
                  <th className="text-right px-4 py-3 text-xs font-medium text-gray-500">Supply</th>
                  <th className="text-right px-4 py-3 text-xs font-medium text-gray-500">Holders</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {issuerAssets.map((asset) => (
                  <tr key={asset.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <Link
                        href={`/assets/${encodeURIComponent(asset.asset_id)}`}
                        className="font-semibold text-gray-900 hover:underline"
                      >
                        {asset.symbol ?? "—"}
                      </Link>
                      {asset.asset_name && (
                        <span className="block text-xs text-gray-400 truncate max-w-[180px]">
                          {asset.asset_name}
                        </span>
                      )}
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
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}

function shortAddr(addr: string) {
  return `${addr.slice(0, 8)}…${addr.slice(-4)}`;
}
