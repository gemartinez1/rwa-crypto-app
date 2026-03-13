const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/v1";

// ---- Core fetch ----

async function apiFetch<T>(
  path: string,
  params?: Record<string, string | number | undefined>,
  options?: RequestInit
): Promise<T> {
  const url = new URL(`${API_BASE}${path}`);
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined) url.searchParams.set(k, String(v));
    });
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options?.headers as Record<string, string>),
  };

  // Server-side: forward the HttpOnly cookie from next/headers
  if (typeof window === "undefined") {
    try {
      const { cookies } = await import("next/headers");
      const cookieStore = await cookies();
      const token = cookieStore.get("access_token")?.value;
      if (token) headers["Cookie"] = `access_token=${token}`;
    } catch {
      // not in a Next.js server context — ignore
    }
  }

  const fetchOptions: RequestInit = {
    ...options,
    headers,
    credentials: "include",
    cache: "no-store",
  };

  const res = await fetch(url.toString(), fetchOptions);

  if (res.status === 401) {
    if (typeof window !== "undefined" && !window.location.pathname.startsWith("/auth/")) {
      window.location.href = "/auth/login";
    }
    throw new Error("Unauthorized");
  }

  if (!res.ok) throw new Error(`API error ${res.status}: ${path}`);
  return res.json();
}

// ---- Auth API calls ----

export interface UserInfo {
  id: string;
  email: string;
  is_active: boolean;
  created_at: string;
}

export async function login(email: string, password: string): Promise<UserInfo> {
  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "include",
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? "Login failed");
  }
  return res.json();
}

export async function logout(): Promise<void> {
  await fetch(`${API_BASE}/auth/logout`, {
    method: "POST",
    credentials: "include",
  });
}

export async function register(email: string, password: string): Promise<UserInfo> {
  const res = await fetch(`${API_BASE}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail ?? "Registration failed");
  }
  return res.json();
}

export async function getMe(): Promise<UserInfo> {
  return apiFetch<UserInfo>("/auth/me");
}

// ---- Types ----

export interface Asset {
  id: string;
  asset_id: string;
  chain_id: number;
  standard: string;
  asset_name: string | null;
  symbol: string | null;
  issuer_id: string | null;
  asset_type: string;
  supply_current: string | null;
  supply_max: string | null;
  holder_count: number;
  transfer_count_30d: number;
  status: string;
  classification_score: number;
  last_indexed_at: string;
  first_seen_at: string;
}

export interface AssetListResponse {
  items: Asset[];
  total: number;
  limit: number;
  offset: number;
}

export interface Issuer {
  id: string;
  chain_id: number;
  address: string;
  display_name: string | null;
  domain: string | null;
  verified: boolean;
  created_at: string;
  updated_at: string;
}

export interface IssuerListResponse {
  items: Issuer[];
  total: number;
  limit: number;
  offset: number;
}

export interface Holder {
  id: number;
  asset_id: string;
  address: string;
  balance: string | null;
  snapshot_at: string;
}

export interface HolderListResponse {
  items: Holder[];
  total: number;
  limit: number;
  offset: number;
}

export interface ActivityEvent {
  id: number;
  asset_id: string | null;
  tx_hash: string;
  event_type: string | null;
  from_address: string | null;
  to_address: string | null;
  amount: string | null;
  ledger_index: number | null;
  occurred_at: string | null;
}

export interface ActivityListResponse {
  items: ActivityEvent[];
  total: number;
  limit: number;
  offset: number;
}

export interface ChainStats {
  chain: string;
  asset_count: number;
  issuer_count: number;
  total_holders: number;
  total_transfers_30d: number;
}

export interface MarketOverview {
  total_assets: number;
  total_issuers: number;
  total_holders: number;
  total_transfers_30d: number;
  by_chain: ChainStats[];
  by_asset_type: Record<string, number>;
}

// ---- API calls ----

export interface RankedAsset {
  asset_id: string;
  symbol: string | null;
  asset_name: string | null;
  asset_type: string;
  holder_count: number;
  transfer_count_30d: number;
  classification_score: number;
}

export interface RankedIssuer {
  id: string;
  display_name: string | null;
  domain: string | null;
  verified: boolean;
  asset_count: number;
  total_holders: number;
}

export interface RankingsResponse {
  top_assets: RankedAsset[];
  top_issuers: RankedIssuer[];
  fastest_growing: RankedAsset[];
  most_active: RankedAsset[];
}

export const getMarketOverview = () =>
  apiFetch<MarketOverview>("/stats/market-overview");

export const getRankings = () =>
  apiFetch<RankingsResponse>("/stats/rankings");

export const getAssets = (params?: {
  chain?: string;
  asset_type?: string;
  standard?: string;
  status?: string;
  limit?: number;
  offset?: number;
}) => apiFetch<AssetListResponse>("/assets", params as Record<string, string | number | undefined>);

export const getAsset = (assetId: string) =>
  apiFetch<Asset>(`/assets/${encodeURIComponent(assetId)}`);

export const getIssuers = (params?: {
  chain?: string;
  verified?: boolean;
  limit?: number;
  offset?: number;
}) => {
  const p = params ? { ...params, verified: params.verified !== undefined ? String(params.verified) : undefined } : undefined;
  return apiFetch<IssuerListResponse>("/issuers", p as Record<string, string | number | undefined>);
};

export const getIssuer = (issuerId: string) =>
  apiFetch<Issuer>(`/issuers/${issuerId}`);

export const getAssetHolders = (assetId: string, limit = 50) =>
  apiFetch<HolderListResponse>(`/assets/${encodeURIComponent(assetId)}/holders`, { limit });

export const getAssetActivity = (assetId: string, limit = 50) =>
  apiFetch<ActivityListResponse>(`/assets/${encodeURIComponent(assetId)}/activity`, { limit });
