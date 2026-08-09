/**
 * execAuth.js — real, server-verified sign-in gating for /exec.
 *
 * Replaces the old obscurity-only `noindex` gate (still applied alongside
 * this, see ExecShell.svelte) with an actual check: Google Identity Services
 * hands the page a signed ID token, this module sends it to the
 * verify-exec-access Netlify Function, and the Function is the one thing
 * that can actually confirm it. See README → Part E for the one-time Google
 * Cloud Console setup and env vars this depends on.
 *
 * Same graceful-degradation shape as gcal.js/driveFiles.js: read the
 * VITE_-prefixed env var at module scope, and let the missing-config case
 * flow through as a normal, non-throwing value rather than an error —
 * isExecAuthConfigured() is what ExecShell.svelte checks to fall back to
 * today's obscurity-only behavior until Part E is done.
 */

const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID

const SESSION_KEY = 'pta-exec-auth'

export function isExecAuthConfigured() {
  return !!CLIENT_ID
}

export function getClientId() {
  return CLIENT_ID
}

/**
 * Send a Google ID token to the Function for verification.
 *
 * Always resolves with the parsed response body — { ok:true, email, exp }
 * on success, or { ok:false, reason } for an expected 401/403/500 — since
 * those are all legitimate outcomes the caller branches on, not failures.
 * Only throws on a genuine transport problem (offline, or a response body
 * that isn't JSON at all, e.g. a crashed function returning an HTML error
 * page) — mirroring gcal.js's `if (!res.ok) throw` idiom for that narrower
 * case only.
 */
export async function verifyCredential(idToken) {
  const res = await fetch('/.netlify/functions/verify-exec-access', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ credential: idToken }),
  })

  try {
    return await res.json()
  } catch {
    throw new Error(`verify-exec-access returned a non-JSON response (${res.status})`)
  }
}

/** Persist a verified session for the rest of this browser tab's lifetime. */
export function saveSession({ email, exp }) {
  sessionStorage.setItem(SESSION_KEY, JSON.stringify({ email, exp }))
}

/**
 * Read back a saved session, honoring Google's own token expiry (exp is a
 * Unix timestamp in seconds). Never throws — missing, corrupted, or expired
 * data are all just "no session," same as never having signed in.
 */
export function loadSession() {
  const raw = sessionStorage.getItem(SESSION_KEY)
  if (!raw) return null

  let parsed
  try {
    parsed = JSON.parse(raw)
  } catch {
    return null
  }

  if (!parsed?.email || !parsed?.exp || parsed.exp * 1000 <= Date.now()) return null
  return parsed
}

export function clearSession() {
  sessionStorage.removeItem(SESSION_KEY)
}
