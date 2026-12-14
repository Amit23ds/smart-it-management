const BASE = (
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"
).replace(/\/$/, "");
export type Params = Record<string, string | number | undefined>;
function query(params: Params = {}) {
  const q = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== "") q.set(k, String(v));
  });
  return q.size ? `?${q}` : "";
}
export async function api<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, {
      ...options,
      cache: "no-store",
      headers: {
        Accept: "application/json",
        ...(options.body ? { "Content-Type": "application/json" } : {}),
        ...options.headers,
      },
    });
  } catch {
    throw new Error(
      "Cannot reach the API. Check that FastAPI is running and CORS allows this frontend.",
    );
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = body?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail
              .map(
                (x: { loc?: (string | number)[]; msg?: string }) =>
                  `${x.loc?.slice(1).join(".") || "Request"}: ${x.msg || "Invalid value"}`,
              )
              .join("; ")
          : `Request failed (${res.status})`;
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}
export const get = <T>(path: string, params?: Params) =>
  api<T>(path + query(params));
export const save = <T>(
  path: string,
  method: "POST" | "PATCH",
  body?: unknown,
) =>
  api<T>(path, {
    method,
    ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
  });
export async function all<T>(path: string, params: Params = {}): Promise<T[]> {
  const result: T[] = [];
  const limit = 200;
  for (let offset = 0; ; offset += limit) {
    const page = await get<T[]>(path, { ...params, offset, limit });
    result.push(...page);
    if (page.length < limit) return result;
  }
}
