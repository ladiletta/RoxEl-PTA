/**
 * Tests for execAuth.js — the browser side of /exec's real sign-in gate.
 * Same "is it configured" discipline as gcal.test.js/driveFiles.test.js:
 * every branch that depends on VITE_GOOGLE_CLIENT_ID being set or missing
 * is pinned explicitly, since silently falling back is only correct for the
 * *unconfigured* case, never once it should be live.
 */
import { describe, it, expect, afterEach, vi } from 'vitest'

afterEach(() => {
  vi.unstubAllGlobals()
  vi.unstubAllEnvs()
  vi.resetModules()
})

async function loadExecAuth({ clientId = 'test-client-id' } = {}) {
  vi.resetModules()
  vi.stubEnv('VITE_GOOGLE_CLIENT_ID', clientId)
  return import('./execAuth.js')
}

describe('isExecAuthConfigured / getClientId', () => {
  it('is configured when a client id is set', async () => {
    const { isExecAuthConfigured, getClientId } = await loadExecAuth()
    expect(isExecAuthConfigured()).toBe(true)
    expect(getClientId()).toBe('test-client-id')
  })

  it('is not configured when the client id is empty', async () => {
    const { isExecAuthConfigured, getClientId } = await loadExecAuth({ clientId: '' })
    expect(isExecAuthConfigured()).toBe(false)
    expect(getClientId()).toBe('')
  })
})

describe('verifyCredential', () => {
  it('resolves with the parsed body on a successful verification', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ({
      status: 200, json: async () => ({ ok: true, email: 'board@example.org', exp: 1893456000 }),
    })))
    const { verifyCredential } = await loadExecAuth()
    expect(await verifyCredential('some-jwt')).toEqual({ ok: true, email: 'board@example.org', exp: 1893456000 })
  })

  it('resolves (does not throw) with the parsed body on an expected 403 denial', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ({
      status: 403, json: async () => ({ ok: false, reason: 'not_authorized' }),
    })))
    const { verifyCredential } = await loadExecAuth()
    expect(await verifyCredential('some-jwt')).toEqual({ ok: false, reason: 'not_authorized' })
  })

  it('posts the credential as JSON to the verify function', async () => {
    let seen
    vi.stubGlobal('fetch', vi.fn(async (url, opts) => {
      seen = { url, opts }
      return { status: 200, json: async () => ({ ok: true }) }
    }))
    const { verifyCredential } = await loadExecAuth()
    await verifyCredential('the-jwt')
    expect(seen.url).toBe('/.netlify/functions/verify-exec-access')
    expect(seen.opts.method).toBe('POST')
    expect(JSON.parse(seen.opts.body)).toEqual({ credential: 'the-jwt' })
  })

  it('throws when the response body is not JSON at all', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ({
      status: 502, json: async () => { throw new SyntaxError('Unexpected token <') },
    })))
    const { verifyCredential } = await loadExecAuth()
    await expect(verifyCredential('x')).rejects.toThrow(/non-JSON/)
  })

  it('rejects when fetch itself fails (offline)', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => { throw new Error('network error') }))
    const { verifyCredential } = await loadExecAuth()
    await expect(verifyCredential('x')).rejects.toThrow('network error')
  })
})

describe('session storage', () => {
  function stubSessionStorage() {
    const store = new Map()
    vi.stubGlobal('sessionStorage', {
      getItem: (k) => (store.has(k) ? store.get(k) : null),
      setItem: (k, v) => store.set(k, v),
      removeItem: (k) => store.delete(k),
    })
    return store
  }

  it('round-trips a saved session', async () => {
    stubSessionStorage()
    const { saveSession, loadSession } = await loadExecAuth()
    const future = Math.floor(Date.now() / 1000) + 3600
    saveSession({ email: 'board@example.org', exp: future })
    expect(loadSession()).toEqual({ email: 'board@example.org', exp: future })
  })

  it('treats an expired session as no session', async () => {
    stubSessionStorage()
    const { saveSession, loadSession } = await loadExecAuth()
    const past = Math.floor(Date.now() / 1000) - 10
    saveSession({ email: 'board@example.org', exp: past })
    expect(loadSession()).toBeNull()
  })

  it('returns null when nothing is stored', async () => {
    stubSessionStorage()
    const { loadSession } = await loadExecAuth()
    expect(loadSession()).toBeNull()
  })

  it('returns null, without throwing, on corrupted JSON', async () => {
    const store = stubSessionStorage()
    const { loadSession } = await loadExecAuth()
    store.set('pta-exec-auth', 'not json')
    expect(loadSession()).toBeNull()
  })

  it('clearSession removes the stored session', async () => {
    stubSessionStorage()
    const { saveSession, loadSession, clearSession } = await loadExecAuth()
    saveSession({ email: 'board@example.org', exp: Math.floor(Date.now() / 1000) + 3600 })
    clearSession()
    expect(loadSession()).toBeNull()
  })
})
