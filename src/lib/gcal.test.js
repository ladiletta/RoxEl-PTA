/**
 * Tests for gcal.js — translating Google Calendar's API shape into the hub's
 * event shape. The exclusive all-day end date is the classic bug here: Google
 * says a one-day event ends the *next* day, which without correction renders
 * every single-day event as a two-day range on the public Calendar.
 */
import { describe, it, expect, afterEach, vi } from 'vitest'
import { parseCategory, parseEnd, mapGCalEvent } from './gcal.js'

/** A Google Calendar API event, all-day by default. */
const gEvent = (over = {}) => ({
  id: 'abc123',
  summary: 'Book Fair',
  start: { date: '2026-04-20' },
  end:   { date: '2026-04-21' },   // exclusive — this is a ONE day event
  ...over,
})

describe('parseCategory', () => {
  it('maps each hashtag to its hub category', () => {
    expect(parseCategory('Read-a-Thon kickoff #fundraising')).toBe('Fundraising')
    expect(parseCategory('#teacher appreciation lunch')).toBe('Teacher Support')
    expect(parseCategory('#governance')).toBe('Governance')
  })

  it('is case-insensitive', () => {
    expect(parseCategory('Spring gala #FUNDRAISING')).toBe('Fundraising')
  })

  it('defaults to Community when there is no tag or no description', () => {
    expect(parseCategory('Just a normal event')).toBe('Community')
    expect(parseCategory('')).toBe('Community')
    expect(parseCategory(null)).toBe('Community')
    expect(parseCategory(undefined)).toBe('Community')
  })
})

describe('parseEnd', () => {
  it('returns null when the corrected end is the start day', () => {
    expect(parseEnd('2026-04-21', '2026-04-20')).toBeNull()
  })

  it('subtracts the exclusive day for a real multi-day range', () => {
    expect(parseEnd('2026-04-24', '2026-04-20')).toBe('2026-04-23')
  })

  it('returns null when there is no end date', () => {
    expect(parseEnd(null, '2026-04-20')).toBeNull()
    expect(parseEnd(undefined, '2026-04-20')).toBeNull()
  })
})

describe('mapGCalEvent', () => {
  it('renders a single all-day event with no end date', () => {
    const e = mapGCalEvent(gEvent())
    expect(e.date).toBe('2026-04-20')
    expect(e.endDate).toBeNull()
  })

  it('keeps the corrected end for a multi-day all-day event', () => {
    const e = mapGCalEvent(gEvent({ end: { date: '2026-04-24' } }))
    expect(e.endDate).toBe('2026-04-23')
  })

  it('takes the date half of a timed event', () => {
    const e = mapGCalEvent(gEvent({
      start: { dateTime: '2026-04-20T18:00:00-04:00' },
      end:   { dateTime: '2026-04-20T19:30:00-04:00' },
    }))
    expect(e.date).toBe('2026-04-20')
    expect(e.endDate).toBe('2026-04-20')
  })

  it('categorizes from the description and strips the tag out of the copy', () => {
    const e = mapGCalEvent(gEvent({ description: 'Bring your wallet #fundraising' }))
    expect(e.category).toBe('Fundraising')
    expect(e.description).toBe('Bring your wallet')
  })

  it('namespaces the id and marks the source, so merges can tell them apart', () => {
    const e = mapGCalEvent(gEvent())
    expect(e.id).toBe('gcal-abc123')
    expect(e.source).toBe('gcal')
  })

  it('falls back to Untitled Event and empty location', () => {
    const e = mapGCalEvent(gEvent({ summary: undefined, location: undefined }))
    expect(e.title).toBe('Untitled Event')
    expect(e.location).toBe('')
  })

  it('flags recurrence only when Google sends a recurrence rule', () => {
    expect(mapGCalEvent(gEvent()).recurring).toBe(false)
    expect(mapGCalEvent(gEvent({ recurrence: ['RRULE:FREQ=MONTHLY'] })).recurring).toBe(true)
  })
})

describe('fetchGCalEvents', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.unstubAllEnvs()
    vi.resetModules()
  })

  /**
   * gcal.js reads its credentials once at module load, so each case stubs the
   * env and re-imports. This also keeps the suite hermetic: Vitest loads the
   * repo's real .env, and tests must not pass or fail based on whether the
   * developer running them happens to have calendar credentials configured.
   */
  async function loadGcal({ id = 'pta@example.com', key = 'test-key' } = {}) {
    vi.resetModules()
    vi.stubEnv('VITE_GOOGLE_CALENDAR_ID', id)
    vi.stubEnv('VITE_GOOGLE_CALENDAR_API_KEY', key)
    return import('./gcal.js')
  }

  const okResponse = (items) => ({ ok: true, json: async () => ({ items }) })

  // Without credentials the public site must degrade quietly to the local
  // event list, not throw in a family's browser.
  it('returns an empty array and makes no request without credentials', async () => {
    const fetchSpy = vi.fn()
    vi.stubGlobal('fetch', fetchSpy)
    const { fetchGCalEvents: fetchNoCreds } = await loadGcal({ id: '', key: '' })
    await expect(fetchNoCreds()).resolves.toEqual([])
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('requests single (expanded) upcoming events in date order', async () => {
    const fetchSpy = vi.fn().mockResolvedValue(okResponse([]))
    vi.stubGlobal('fetch', fetchSpy)
    const { fetchGCalEvents: fetchOk } = await loadGcal()
    await fetchOk()

    const url = new URL(fetchSpy.mock.calls[0][0])
    expect(url.searchParams.get('singleEvents')).toBe('true')
    expect(url.searchParams.get('orderBy')).toBe('startTime')
    expect(url.searchParams.get('key')).toBe('test-key')
    expect(url.pathname).toContain(encodeURIComponent('pta@example.com'))
  })

  it('drops cancelled events and maps the rest', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(okResponse([
      gEvent({ id: 'live' }),
      gEvent({ id: 'gone', status: 'cancelled' }),
    ])))
    const { fetchGCalEvents: fetchOk } = await loadGcal()
    const events = await fetchOk()
    expect(events.map(e => e.id)).toEqual(['gcal-live'])
  })

  it('tolerates a response with no items array', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, json: async () => ({}) }))
    const { fetchGCalEvents: fetchOk } = await loadGcal()
    await expect(fetchOk()).resolves.toEqual([])
  })

  it('throws with the status code when Google rejects the request', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: false, status: 403, text: async () => 'forbidden',
    }))
    const { fetchGCalEvents: fetchErr } = await loadGcal()
    await expect(fetchErr()).rejects.toThrow(/403/)
  })
})
