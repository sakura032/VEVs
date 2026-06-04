import { fetchApiJson } from "../../../lib/api/fetchApiJson";

export function fetchLrGnnDemo() {
  return fetchApiJson("/api/lr-gnn/demo");
}

export function predictLrPair(payload) {
  return fetchApiJson("/api/lr-gnn/predict", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
