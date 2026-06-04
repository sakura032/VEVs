import { useEffect, useState } from "react";

import { fetchLrGnnDemo } from "../services/api";
import { normalizeLrGnnDemo } from "../services/demo";

export function useLrGnnDemoData() {
  const [demoState, setDemoState] = useState({
    status: "loading",
    demo: null,
    error: null,
  });

  useEffect(() => {
    let cancelled = false;
    setDemoState({ status: "loading", demo: null, error: null });

    fetchLrGnnDemo()
      .then((payload) => {
        if (cancelled) {
          return;
        }
        setDemoState({
          status: "loaded",
          demo: normalizeLrGnnDemo(payload),
          error: null,
        });
      })
      .catch((error) => {
        if (cancelled) {
          return;
        }
        setDemoState({ status: "error", demo: null, error });
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return demoState;
}
