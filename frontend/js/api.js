async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : `Ошибка сервера (${response.status})`);
  }
  return body;
}

async function getEquipment() {
  return request("/equipment/");
}

async function createEquipment(payload) {
  return request("/equipment/", { method: "POST", body: JSON.stringify(payload) });
}
