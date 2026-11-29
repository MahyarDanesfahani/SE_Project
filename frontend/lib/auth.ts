const API = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function saveTokens(accessToken: string, refreshToken: string) {
  localStorage.setItem("zu_access_token", accessToken);
  localStorage.setItem("zu_refresh_token", refreshToken);
}

export function clearTokens() {
  localStorage.removeItem("zu_access_token");
  localStorage.removeItem("zu_refresh_token");
}

export async function refreshAccessToken(): Promise<string | null> {
  const refreshToken = localStorage.getItem("zu_refresh_token");
  if (!refreshToken) return null;
  const response = await fetch(`${API}/auth/refresh`, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({refresh_token: refreshToken})});
  if (!response.ok) { clearTokens(); return null; }
  const body = await response.json(); saveTokens(body.access_token, body.refresh_token); return body.access_token;
}

export async function authenticatedFetch(path: string, init: RequestInit = {}): Promise<Response> {
  let token = localStorage.getItem("zu_access_token");
  const request = () => fetch(`${API}${path}`, {...init, headers: {...(init.headers ?? {}), Authorization: `Bearer ${token}`} });
  let response = await request();
  if (response.status === 401) { token = await refreshAccessToken(); if (token) response = await request(); }
  return response;
}

export async function logout() {
  const refreshToken = localStorage.getItem("zu_refresh_token");
  if (refreshToken) await fetch(`${API}/auth/logout`, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({refresh_token: refreshToken})});
  clearTokens();
}
