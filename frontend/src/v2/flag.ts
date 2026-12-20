/**
 * The v2 preview is off unless the address has ?v2 (for example http://localhost:5173/?v2).
 * ?v2=north or ?v2=south opens that chapter's intro page directly.
 * Nothing in the v1 app reads this, so without ?v2 the app behaves exactly as before.
 */
const params = new URLSearchParams(window.location.search);

export const V2_ON = params.has("v2");
export const V2_START_CHAPTER = params.get("v2");
