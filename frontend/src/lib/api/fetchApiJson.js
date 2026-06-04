export async function fetchApiJson(url, options = {}) {
  const { headers, body, ...restOptions } = options;
  const requestHeaders = {
    Accept: "application/json",
    ...headers,
  };

  if (typeof body === "string" && !requestHeaders["Content-Type"]) {
    requestHeaders["Content-Type"] = "application/json";
  }

  const response = await fetch(url, {
    ...restOptions,
    body,
    headers: requestHeaders,
  });

  const rawText = await response.text();
  let payload = null;

  if (rawText) {
    try {
      payload = JSON.parse(rawText);
    } catch {
      payload = null;
    }
  }

  const errorMessage =
    payload?.message || `接口请求失败：${url}（状态码 ${response.status}）`;

  if (!response.ok || payload?.status === "error") {
    const error = new Error(errorMessage);
    error.status = response.status;
    error.details = payload?.details ?? null;
    throw error;
  }

  return payload?.data ?? payload;
}
