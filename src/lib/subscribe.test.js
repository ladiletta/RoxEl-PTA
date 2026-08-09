/**
 * Tests for subscribe.js — the calendar subscription links.
 *
 * Two bug classes are worth guarding here, and neither is visible by reading
 * the page:
 *
 *   1. A calendar id is an email address, so it *must* be percent-encoded into
 *      the feed path. An un-encoded '@' produces a URL that looks fine in the
 *      markup and silently 404s for every family who taps it.
 *   2. When the calendar isn't configured, the links have to collapse to null
 *      so the UI can hide itself. Returning a half-built URL instead would put
 *      a dead "Subscribe" button on the public site.
 *
 * The single-URL builders take their id explicitly so most of the suite never
 * reads the repo's real .env, which Vitest does load. subscribeLinks() falls
 * back to the env value by design, so its default is exercised in its own
 * block with the environment stubbed.
 */
import { describe, it, expect, afterEach, vi } from 'vitest'
import { icsUrl, webcalUrl, googleAddUrl, subscribeLinks } from './subscribe.js'

const ID = 'roxboro-pta@group.calendar.google.com'

// Kept on one unbroken line on purpose: tools/tests/test_qr_poster.py reads
// this file to prove the printed QR encodes the same feed as these buttons.
const EXPECTED_ICS = 'https://calendar.google.com/calendar/ical/roxboro-pta%40group.calendar.google.com/public/basic.ics'

/** Every value that should be treated as "no calendar configured". */
const UNCONFIGURED = [undefined, null, '', '   ', 0, false, {}]

/** Same list minus undefined, which means "fall back to .env", not "absent". */
const UNCONFIGURED_EXPLICIT = UNCONFIGURED.filter(v => v !== undefined)

/**
 * subscribe.js captures VITE_GOOGLE_CALENDAR_ID at module load, so a fresh
 * import is the only way to test a different environment — same pattern as
 * gcal.test.js.
 */
async function loadSubscribe(id) {
  vi.resetModules()
  if (id === undefined) vi.stubEnv('VITE_GOOGLE_CALENDAR_ID', '')
  else vi.stubEnv('VITE_GOOGLE_CALENDAR_ID', id)
  return import('./subscribe.js')
}

afterEach(() => {
  vi.unstubAllEnvs()
  vi.resetModules()
})

describe('icsUrl', () => {
  it('builds the public feed URL Google serves for a public calendar', () => {
    expect(icsUrl(ID)).toBe(EXPECTED_ICS)
  })

  it('percent-encodes the @ rather than leaving it raw in the path', () => {
    expect(icsUrl(ID)).toContain('%40')
    expect(icsUrl(ID)).not.toContain('@')
  })

  it('trims a calendar id that picked up whitespace in .env', () => {
    expect(icsUrl(`  ${ID}\t`)).toBe(icsUrl(ID))
  })

  it('returns null for anything that is not a real id', () => {
    for (const value of UNCONFIGURED) expect(icsUrl(value)).toBeNull()
  })
})

describe('webcalUrl', () => {
  it('is the https feed with the scheme swapped, so phones offer to subscribe', () => {
    expect(webcalUrl(ID)).toBe(icsUrl(ID).replace('https://', 'webcal://'))
  })

  it('returns null for anything that is not a real id', () => {
    for (const value of UNCONFIGURED) expect(webcalUrl(value)).toBeNull()
  })
})

describe('googleAddUrl', () => {
  it('points at Google’s add-calendar screen with the id as cid', () => {
    expect(googleAddUrl(ID)).toBe(
      'https://calendar.google.com/calendar/u/0/r' +
      '?cid=roxboro-pta%40group.calendar.google.com'
    )
  })

  it('returns null for anything that is not a real id', () => {
    for (const value of UNCONFIGURED) expect(googleAddUrl(value)).toBeNull()
  })
})

describe('subscribeLinks', () => {
  it('returns all three links for a configured calendar', () => {
    expect(subscribeLinks(ID)).toEqual({
      ics:    icsUrl(ID),
      webcal: webcalUrl(ID),
      google: googleAddUrl(ID),
    })
  })

  it('returns null — not an object of nulls — when unconfigured, so the UI can hide', () => {
    for (const value of UNCONFIGURED_EXPLICIT) expect(subscribeLinks(value)).toBeNull()
  })

  it('never leaks a raw address into any URL, including a gmail-style id', () => {
    for (const url of Object.values(subscribeLinks('roxelpta@gmail.com'))) {
      expect(url).not.toContain('@')
    }
  })

  it('falls back to VITE_GOOGLE_CALENDAR_ID when called with no argument', async () => {
    const { subscribeLinks: fromEnv, icsUrl: buildIcs } = await loadSubscribe(ID)
    expect(fromEnv().ics).toBe(buildIcs(ID))
  })

  it('is null with no argument when the calendar was never configured', async () => {
    const { subscribeLinks: fromEnv } = await loadSubscribe(undefined)
    expect(fromEnv()).toBeNull()
  })
})
