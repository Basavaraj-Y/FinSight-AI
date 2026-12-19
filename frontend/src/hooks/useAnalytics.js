import { useEffect, useState } from "react";
import { api, message } from "../services/api";

// Cancel old requests when switching months or navigating away.
export function useAnalytics(month, routes, revision = null) {
  const [state, setState] = useState({});
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    const names = routes.split(" ");
    const request = { month, routes, revision, attempt };
    Promise.all(
      names.map(async (name) => {
        const { data } = await api.get("analytics/" + name + "/", {
          params: { month },
          signal,
        });
        return [name, data];
      }),
    )
      .then((entries) => {
        if (!signal.aborted)
          setState({ ...request, data: Object.fromEntries(entries) });
      })
      .catch((error) => {
        if (!signal.aborted) setState({ ...request, error: message(error) });
      });
    return () => controller.abort();
  }, [month, routes, revision, attempt]);
  if (
    state.month !== month ||
    state.routes !== routes ||
    state.revision !== revision ||
    state.attempt !== attempt
  )
    return {};
  return { ...state, retry: () => setAttempt((n) => n + 1) };
}
