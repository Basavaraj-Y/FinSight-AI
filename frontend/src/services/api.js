import axios from "axios";
const baseURL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";
const auth = axios.create({ baseURL, timeout: 20000 });
export const api = axios.create({ baseURL, timeout: 30000 });
const key = "finsight.session";
export function session() {
  return JSON.parse(sessionStorage.getItem(key) || "null");
}
function store(tokens) {
  sessionStorage.setItem(key, JSON.stringify(tokens));
}
function clear(reason = "") {
  sessionStorage.removeItem(key);
  window.location.replace("/login" + reason);
}
export async function login(email, password, name) {
  if (name)
    await auth.post("auth/register/", { email, password, full_name: name });
  const { data } = await auth.post("auth/login/", { email, password });
  store(data);
}
export async function logout() {
  try {
    await api.post("auth/logout/", { refresh: session()?.refresh });
    clear();
  } catch {
    clear("?local=1");
  }
}
api.interceptors.request.use((config) => {
  const tokens = session();
  if (!tokens) throw new Error("Sign in required.");
  config.headers.Authorization = "Bearer " + tokens.access;
  return config;
});
let refreshing;
async function refresh(tokens) {
  try {
    const { data } = await auth.post("auth/refresh/", {
      refresh: tokens.refresh,
    });
    if (session()?.refresh !== tokens.refresh)
      throw new Error("Session changed.");
    store({ ...tokens, ...data });
  } catch (error) {
    if (
      [400, 401].includes(error.response?.status) &&
      session()?.refresh === tokens.refresh
    )
      clear("?expired=1");
    throw error;
  } finally {
    refreshing = null;
  }
}
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { config, response } = error;
    const tokens = session();
    if (!tokens || response?.status !== 401) throw error;
    if (config.retried) {
      clear("?expired=1");
      throw error;
    }
    config.retried = true;
    if (config.headers.Authorization === "Bearer " + tokens.access) {
      refreshing ??= refresh(tokens);
      await refreshing;
    }
    return api.request(config);
  },
);
export function message(error) {
  const body = error.response?.data;
  if (!body || typeof body !== "object")
    return "Cannot reach FinSight. Check your connection and try again.";
  return Object.entries(body)
    .map(([key, value]) =>
      ["detail", "non_field_errors", "__all__"].includes(key)
        ? String(value)
        : key + ": " + value,
    )
    .join(" · ");
}
export async function all(path) {
  const rows = [];
  for (let page = 1; ; page++) {
    const { data } = await api.get(path, { params: { page } });
    rows.push(...data.results);
    if (!data.next) return rows;
  }
}
export function transaction(item) {
  return {
    ...item,
    category_id: item.category,
    amount: Number(item.amount),
    type: item.transaction_type,
    category: item.category_name,
    date: item.transaction_date,
    payment: item.payment_method,
  };
}
export const ledger = async () => (await all("transactions/")).map(transaction);
export function account(data) {
  return { ...data, name: data.full_name || data.email };
}
