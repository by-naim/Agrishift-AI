/**
 * jwt.js — read the payload of a JWT in the browser (no signature check).
 *
 * JWTs use base64url ("-" and "_", no "=" padding). window.atob only accepts
 * standard base64 and throws on "-" or "_", so the payload is converted first.
 */

export function decodeJwtPayload(token) {
  if (typeof token !== "string") return null;
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  try {
    let b64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    while (b64.length % 4) b64 += "=";
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    return JSON.parse(new TextDecoder().decode(bytes));
  } catch {
    return null;
  }
}

export function isTokenExpired(token, nowSeconds = Math.floor(Date.now() / 1000)) {
  const payload = decodeJwtPayload(token);
  if (!payload) return true;
  if (!payload.exp) return false;
  return payload.exp < nowSeconds;
}
