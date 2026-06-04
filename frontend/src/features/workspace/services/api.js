import { fetchApiJson } from "../../../lib/api/fetchApiJson";

export function fetchBackendHealth() {
  return fetchApiJson("/api/health");
}

export function fetchProjectSummary() {
  return fetchApiJson("/api/summary");
}
