export async function api(path, method = "GET", data) {
  const token = sessionStorage.token;
  const r = await fetch((import.meta.env.VITE_API_URL || "/api") + path, {
    method,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: "Bearer " + token } : {}),
    },
    body: JSON.stringify(data),
  });
  const body = await r.json().catch(() => ({}));
  if (!r.ok) {
    if (r.status === 429) throw new Error("Too many attempts. Wait one minute and try again.");
    if (r.status === 401 && token === sessionStorage.token)
      sessionStorage.removeItem("token");
    throw new Error(
      body.detail || "Could not connect to MOMATO. Check the API server.",
    );
  }
  return body;
}
