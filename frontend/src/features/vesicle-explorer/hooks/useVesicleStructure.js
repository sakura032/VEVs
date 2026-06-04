import { useEffect, useState } from "react";

import { loadGro } from "../../../lib/loaders/loadGro";

const structureCache = new Map();

export function useVesicleStructure(selectedDataset) {
  const [structureState, setStructureState] = useState({
    status: "idle",
    structure: null,
    error: null,
  });

  useEffect(() => {
    const structureUrl = selectedDataset?.structure_url ?? null;

    if (!structureUrl) {
      setStructureState({ status: "idle", structure: null, error: null });
      return;
    }

    const cachedStructure = structureCache.get(structureUrl);
    if (cachedStructure) {
      setStructureState({ status: "loaded", structure: cachedStructure, error: null });
      return;
    }

    let cancelled = false;
    setStructureState({ status: "loading", structure: null, error: null });

    loadGro(structureUrl)
      .then((structure) => {
        if (cancelled) {
          return;
        }
        structureCache.set(structureUrl, structure);
        setStructureState({ status: "loaded", structure, error: null });
      })
      .catch((error) => {
        if (cancelled) {
          return;
        }
        setStructureState({ status: "error", structure: null, error });
      });

    return () => {
      cancelled = true;
    };
  }, [selectedDataset]);

  return structureState;
}
