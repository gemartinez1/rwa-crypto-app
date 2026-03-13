import { getIssuers } from "@/lib/api";
import { VerifiedBadge } from "@/components/Badge";
import Link from "next/link";
import { Building2 } from "lucide-react";

interface Props {
  searchParams: Promise<{ offset?: string }>;
}

const LIMIT = 20;

export default async function IssuersPage({ searchParams }: Props) {
  const params = await searchParams;
  const offset = Number(params.offset ?? 0);

  const data = await getIssuers({ limit: LIMIT, offset }).catch(() => null);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Issuers</h1>
        <p className="text-gray-500 mt-1 text-sm">
          {data ? `${data.total.toLocaleString()} known token issuers on XRPL` : ""}
        </p>
      </div>

      {!data ? (
        <p className="text-gray-400 py-12 text-center">Could not load issuers.</p>
      ) : data.items.length === 0 ? (
        <p className="text-gray-400 py-12 text-center">No issuers yet.</p>
      ) : (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {data.items.map((issuer) => (
              <Link
                key={issuer.id}
                href={`/issuers/${issuer.id}`}
                className="bg-white rounded-xl border border-gray-200 p-5 hover:border-gray-400 transition-colors group"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="flex items-center gap-2.5">
                    <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center shrink-0">
                      <Building2 size={14} className="text-gray-400" />
                    </div>
                    <div>
                      <p className="font-semibold text-gray-900 group-hover:underline">
                        {issuer.display_name ?? shortAddr(issuer.address)}
                      </p>
                      {issuer.domain && (
                        <p className="text-xs text-gray-400 mt-0.5">{issuer.domain}</p>
                      )}
                    </div>
                  </div>
                  <VerifiedBadge verified={issuer.verified} />
                </div>
                <p className="font-mono text-xs text-gray-300 mt-3 truncate">
                  {issuer.address}
                </p>
                <p className="text-xs text-gray-400 mt-2">
                  Since {new Date(issuer.created_at).toLocaleDateString()}
                </p>
              </Link>
            ))}
          </div>

          {/* Pagination */}
          <div className="flex items-center justify-between text-sm text-gray-500">
            <span>
              {offset + 1}–{Math.min(offset + LIMIT, data.total)} of {data.total.toLocaleString()}
            </span>
            <div className="flex gap-2">
              {offset > 0 && (
                <Link
                  href={`/issuers?offset=${offset - LIMIT}`}
                  className="px-3 py-1.5 rounded border border-gray-200 hover:bg-gray-50"
                >
                  ← Prev
                </Link>
              )}
              {offset + LIMIT < data.total && (
                <Link
                  href={`/issuers?offset=${offset + LIMIT}`}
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

function shortAddr(addr: string) {
  return `${addr.slice(0, 8)}…${addr.slice(-4)}`;
}
