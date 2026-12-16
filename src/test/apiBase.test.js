import { describe, it, expect, vi, afterEach } from "vitest";
import { API_BASE_URL } from "../services/api";
import { fetchDistricts } from "../services/nasaService";

describe("one backend URL for every service", () => {
  afterEach(() => vi.restoreAllMocks());

  it("nasaService calls the same base URL as api.js", async () => {
    const spy = vi.spyOn(globalThis, "fetch").mockResolvedValue({ ok: true, json: async () => ({ districts: [] }) });
    await fetchDistricts();
    expect(spy.mock.calls[0][0].startsWith(API_BASE_URL)).toBe(true);
  });
});
