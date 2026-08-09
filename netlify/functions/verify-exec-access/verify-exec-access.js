// verify-exec-access — the repo's one Netlify Function (Pattern 4, see
// README → Integration Policy → "Pattern 4 — Netlify Function"). Stateless:
// it verifies a Google Sign-In ID token and answers yes/no. It never writes
// anything anywhere — no datastore, per the hard line in that section.
//
// Flow: the browser (src/lib/execAuth.js) POSTs { credential } — the raw
// Google ID token handed to the page by Google Identity Services — and this
// function checks three things in order: (1) is the token a genuine, current
// Google ID token issued for OUR client id, (2) is its email verified, and
// (3) does that email/domain match who the board has allow-listed for /exec.
// See README → Part E for the one-time Google Cloud Console setup this reads
// env vars from.
import { OAuth2Client } from 'google-auth-library'

// Given an already-verified token payload, decide whether it belongs to
// someone allowed into /exec. Split out from the HTTP handler below so it's
// testable directly, with no request/response mocking required.
export function isAuthorized(payload, env) {
  if (!payload?.email_verified) return false

  const domain = env.EXEC_ALLOWED_GOOGLE_DOMAIN?.trim()
  if (domain && payload.hd === domain) return true

  const allowedEmails = (env.EXEC_ALLOWED_GOOGLE_EMAILS || '')
    .split(',')
    .map((e) => e.trim().toLowerCase())
    .filter(Boolean)
  if (allowedEmails.length && allowedEmails.includes(payload.email?.toLowerCase())) {
    return true
  }

  return false
}

function json(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  })
}

export default async (req) => {
  if (req.method !== 'POST') {
    return json(405, { ok: false, reason: 'method_not_allowed' })
  }

  const env = process.env
  const clientId = env.VITE_GOOGLE_CLIENT_ID
  const hasAllowList = Boolean(env.EXEC_ALLOWED_GOOGLE_DOMAIN || env.EXEC_ALLOWED_GOOGLE_EMAILS)

  // Board hasn't finished the one-time Part E setup yet. This is distinct
  // from a denied sign-in — the browser side (execAuth.js) treats it as
  // "not configured" and falls back to today's obscurity-only behavior
  // rather than showing a confusing "access denied" to every board member.
  if (!clientId || !hasAllowList) {
    return json(500, { ok: false, reason: 'not_configured' })
  }

  let credential
  try {
    const body = await req.json()
    credential = body?.credential
    if (typeof credential !== 'string' || !credential) throw new Error('missing credential')
  } catch {
    return json(400, { ok: false, reason: 'bad_request' })
  }

  const client = new OAuth2Client(clientId)
  let payload
  try {
    const ticket = await client.verifyIdToken({ idToken: credential, audience: clientId })
    payload = ticket.getPayload()
  } catch {
    // Bad signature, expired, wrong audience/issuer — all collapse to one
    // response so we never hint at which check failed.
    return json(401, { ok: false, reason: 'invalid_token' })
  }

  if (!isAuthorized(payload, env)) {
    return json(403, { ok: false, reason: 'not_authorized' })
  }

  // exp is Google's own claim, passed straight through — not invented here.
  return json(200, { ok: true, email: payload.email, exp: payload.exp })
}
