import { fetchApiJson } from "../../../lib/api/fetchApiJson";

export function fetchVesicleDatasets() {
  return fetchApiJson("/api/vesicle/datasets");
}
