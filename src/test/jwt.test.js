import { describe, it, expect } from "vitest";
import { decodeJwtPayload, isTokenExpired } from "../utils/jwt";

const b64url = (obj) =>
  btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(obj))))
    .replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const token = (payload) => `h.${b64url(payload)}.s`;

describe("JWT helpers (src/utils/jwt.js)", () => {
  it("decodes base64url payloads that plain atob rejects", () => {
    // "sub" chosen so the encoded payload contains "-" or "_"
    const payload = { sub: "rahim>>?@example.com", exp: 4102444800 };
    const t = token(payload);
    expect(t.split(".")[1]).toMatch(/[-_]/);
    expect(decodeJwtPayload(t)).toEqual(payload);
  });

  it("decodes UTF-8 text such as Bangla names", () => {
    expect(decodeJwtPayload(token({ name: "রহিম" })).name).toBe("রহিম");
  });

  it("reports expiry correctly", () => {
    expect(isTokenExpired(token({ exp: 100 }), 200)).toBe(true);
    expect(isTokenExpired(token({ exp: 300 }), 200)).toBe(false);
    expect(isTokenExpired(token({ sub: "x" }), 200)).toBe(false);
    expect(isTokenExpired("not-a-jwt")).toBe(true);
    expect(isTokenExpired(null)).toBe(true);
  });
});
