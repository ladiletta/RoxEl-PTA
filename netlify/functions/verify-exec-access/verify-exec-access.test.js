/**
 * Tests for verify-exec-access — the one Netlify Function in this repo.
 * `isAuthorized` (pure allow/deny given an already-verified payload) is
 * pinned directly; the HTTP handler is exercised end-to-end with
 * OAuth2Client#verifyIdToken mocked, since we're not about to sign real
 * Google JWTs in a unit test. See README → Part E for what the real Google
 * Cloud Console setup this exists to check looks like.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'

const verifyIdToken = vi.fn()
vi.mock('google-auth-library', () => ({
  OAuth2Client: vi.fn().mockImplementation(() => ({ verifyIdToken })),
}))

const { default: handler, isAuthorized } = await import('./verify-exec-access.js')

function request({ method = 'POST', body } = {}) {
  return new Request('https://example.org/.netlify/functions/verify-exec-access', {
    method,
    body: body === undefined ? undefined : JSON.stringify(body),
  })
}

const CONFIGURED_ENV = {
  VITE_GOOGLE_CLIENT_ID: 'client-123.apps.googleusercontent.com',
  EXEC_ALLOWED_GOOGLE_EMAILS: 'board@example.org, Other@Example.ORG',
}

describe('isAuthorized', () => {
  it('denies an unverified email regardless of domain/allow-list match', () => {
    expect(isAuthorized(
      { email_verified: false, email: 'board@example.org', hd: 'example.org' },
      { EXEC_ALLOWED_GOOGLE_EMAILS: 'board@example.org' },
    )).toBe(false)
  })

  it('allows a Workspace hosted-domain match', () => {
    expect(isAuthorized(
      { email_verified: true, email: 'anyone@example.org', hd: 'example.org' },
      { EXEC_ALLOWED_GOOGLE_DOMAIN: 'example.org' },
    )).toBe(true)
  })

  it('allows an email on the allow-list, case-insensitively', () => {
    expect(isAuthorized(
      { email_verified: true, email: 'Board@Example.org' },
      { EXEC_ALLOWED_GOOGLE_EMAILS: 'board@example.org' },
    )).toBe(true)
  })

  it('denies an email that matches neither the domain nor the allow-list', () => {
    expect(isAuthorized(
      { email_verified: true, email: 'stranger@gmail.com', hd: undefined },
      { EXEC_ALLOWED_GOOGLE_DOMAIN: 'example.org', EXEC_ALLOWED_GOOGLE_EMAILS: 'board@example.org' },
    )).toBe(false)
  })

  it('denies when neither allow-list var is set', () => {
    expect(isAuthorized({ email_verified: true, email: 'board@example.org' }, {})).toBe(false)
  })
})

describe('handler', () => {
  const REAL_ENV = process.env

  beforeEach(() => {
    verifyIdToken.mockReset()
  })

  afterEach(() => {
    process.env = REAL_ENV
  })

  it('rejects non-POST requests', async () => {
    process.env = { ...CONFIGURED_ENV }
    const res = await handler(request({ method: 'GET' }))
    expect(res.status).toBe(405)
    expect((await res.json()).reason).toBe('method_not_allowed')
  })

  it('reports not_configured when the client id is missing', async () => {
    process.env = { EXEC_ALLOWED_GOOGLE_EMAILS: 'board@example.org' }
    const res = await handler(request({ body: { credential: 'x' } }))
    expect(res.status).toBe(500)
    expect((await res.json()).reason).toBe('not_configured')
  })

  it('reports not_configured when neither allow-list var is set', async () => {
    process.env = { VITE_GOOGLE_CLIENT_ID: 'client-123' }
    const res = await handler(request({ body: { credential: 'x' } }))
    expect(res.status).toBe(500)
    expect((await res.json()).reason).toBe('not_configured')
  })

  it('rejects a request with no credential in the body', async () => {
    process.env = { ...CONFIGURED_ENV }
    const res = await handler(request({ body: {} }))
    expect(res.status).toBe(400)
    expect((await res.json()).reason).toBe('bad_request')
  })

  it('rejects a request with an unparseable body', async () => {
    process.env = { ...CONFIGURED_ENV }
    const res = await handler(new Request('https://example.org/x', { method: 'POST', body: '{not json' }))
    expect(res.status).toBe(400)
  })

  it('reports invalid_token when verification throws', async () => {
    process.env = { ...CONFIGURED_ENV }
    verifyIdToken.mockRejectedValue(new Error('Token used too late'))
    const res = await handler(request({ body: { credential: 'expired' } }))
    expect(res.status).toBe(401)
    expect((await res.json()).reason).toBe('invalid_token')
  })

  it('reports not_authorized for a valid token from a non-allow-listed account', async () => {
    process.env = { ...CONFIGURED_ENV }
    verifyIdToken.mockResolvedValue({
      getPayload: () => ({ email_verified: true, email: 'stranger@gmail.com', exp: 1893456000 }),
    })
    const res = await handler(request({ body: { credential: 'valid-but-unknown' } }))
    expect(res.status).toBe(403)
    expect((await res.json()).reason).toBe('not_authorized')
  })

  it('succeeds for a valid token from an allow-listed email', async () => {
    process.env = { ...CONFIGURED_ENV }
    verifyIdToken.mockResolvedValue({
      getPayload: () => ({ email_verified: true, email: 'board@example.org', exp: 1893456000 }),
    })
    const res = await handler(request({ body: { credential: 'valid' } }))
    expect(res.status).toBe(200)
    expect(await res.json()).toEqual({ ok: true, email: 'board@example.org', exp: 1893456000 })
  })

  it('succeeds for a valid token matching the Workspace domain', async () => {
    process.env = {
      VITE_GOOGLE_CLIENT_ID: 'client-123',
      EXEC_ALLOWED_GOOGLE_DOMAIN: 'roxel-pta.org',
    }
    verifyIdToken.mockResolvedValue({
      getPayload: () => ({ email_verified: true, email: 'someone@roxel-pta.org', hd: 'roxel-pta.org', exp: 1893456000 }),
    })
    const res = await handler(request({ body: { credential: 'valid' } }))
    expect(res.status).toBe(200)
    expect((await res.json()).ok).toBe(true)
  })
})
