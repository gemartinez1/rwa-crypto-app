"use client";

interface Props {
  total: number;
  limit: number;
  offset: number;
  onPage: (offset: number) => void;
}

export function Pagination({ total, limit, offset, onPage }: Props) {
  const page = Math.floor(offset / limit) + 1;
  const totalPages = Math.ceil(total / limit);
  if (totalPages <= 1) return null;

  return (
    <div className="flex items-center justify-between text-sm text-gray-500 mt-4">
      <span>
        {offset + 1}–{Math.min(offset + limit, total)} of {total.toLocaleString()}
      </span>
      <div className="flex gap-2">
        <button
          disabled={page === 1}
          onClick={() => onPage(offset - limit)}
          className="px-3 py-1.5 rounded border border-gray-200 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          ← Prev
        </button>
        <button
          disabled={page === totalPages}
          onClick={() => onPage(offset + limit)}
          className="px-3 py-1.5 rounded border border-gray-200 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
        >
          Next →
        </button>
      </div>
    </div>
  );
}
