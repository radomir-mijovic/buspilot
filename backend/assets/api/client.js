const getCookie = (name) =>
  document.cookie
    .split("; ")
    .find((c) => c.startsWith(name + "="))
    ?.split("=")[1];

const request = async (method, url, data) => {
  const isForm = data instanceof FormData;

  const res = await fetch(url, {
    method,
    credentials: "same-origin",
    headers: {
      ...(isForm ? {} : { "Content-Type": "application/json" }),
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: isForm ? data : data ? JSON.stringify(data) : undefined,
  });
  const body = res.status === 204 ? null : await res.json().catch(() => null);

  if (!res.ok) {
    throw Object.assign(new Error(`HTTP ${res.status}`), { fields: body });
  }

  return body;
};

export const api = {
  get: (u) => request("GET", u),
  post: (u, d) => request("POST", u, d),
  put: (u, d) => request("PUT", u, d),
  patch: (u, d) => request("PATCH", u, d),
  delete: (u) => request("DELETE", u),
};
