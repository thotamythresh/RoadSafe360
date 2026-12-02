window.RoadSafeAPI = {
  baseUrl: window.ROADSAFE_API_BASE_URL || window.location.origin,
  queryString(params) {
    const query = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== "" && value !== null && value !== undefined) {
        query.set(key, value);
      }
    });
    const serialized = query.toString();
    return serialized ? `?${serialized}` : "";
  },
  async request(path, options = {}) {
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...options,
      headers: { "Content-Type": "application/json", ...(options.headers || {}) }
    });
    let body;
    try { body = await response.json(); } catch (_) { body = null; }
    if (!response.ok) {
      const detail = body && body.detail ? body.detail : `Request failed with status ${response.status}`;
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }
    return body;
  },
  health: () => window.RoadSafeAPI.request("/health"),
  predict: (features, options = {}) => window.RoadSafeAPI.request("/predict", {
    method: "POST",
    body: JSON.stringify({ features, record_history: options.recordHistory !== false })
  }),
  predictionSample: (params) => window.RoadSafeAPI.request(
    `/api/prediction/sample${window.RoadSafeAPI.queryString(params)}`
  ),
  createEmergencyRequest: (request) => window.RoadSafeAPI.request(
    "/api/emergency-requests",
    { method: "POST", body: JSON.stringify(request) }
  ),
  dashboard: () => window.RoadSafeAPI.request("/api/dashboard/summary"),
  analytics: (params) => window.RoadSafeAPI.request(`/api/analytics${window.RoadSafeAPI.queryString(params)}`),
  hotspots: (params) => window.RoadSafeAPI.request(`/api/hotspots${window.RoadSafeAPI.queryString(params)}`)
};
