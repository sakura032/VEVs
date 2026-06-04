import { useEffect, useState } from "react";

import { fetchBackendHealth, fetchProjectSummary } from "../services/api";

export function useProjectSnapshot() {
  const [snapshot, setSnapshot] = useState({
    status: "loading",
    health: null,
    summary: null,
    error: null,
  });

  useEffect(() => {
    let cancelled = false;

    setSnapshot({
      status: "loading",
      health: null,
      summary: null,
      error: null,
    });

    Promise.all([fetchBackendHealth(), fetchProjectSummary()])
      .then(([health, summary]) => {
        if (cancelled) {
          return;
        }

        setSnapshot({
          status: "loaded",
          health,
          summary,
          error: null,
        });
      })
      .catch((error) => {
        if (cancelled) {
          return;
        }

        setSnapshot({
          status: "error",
          health: null,
          summary: null,
          error,
        });
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return snapshot;
}
