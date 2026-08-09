/**
 * gcal.js — Fetches events from the PTA's public Google Calendar.
 *
 * Requirements:
 *   1. The PTA calendar must be set to "public" in Google Calendar settings.
 *   2. Set VITE_GOOGLE_CALENDAR_ID and VITE_GOOGLE_CALENDAR_API_KEY in .env.
 *
 * Category tagging: add a hashtag to a calendar event's description to
 * assign it a hub category. Defaults to 'Community' if no tag is found.
 *   #fundraising  #community  #enrichment  #teacher  #governance  #events
 */

const CALENDAR_ID = import.meta.env.VITE_GOOGLE_CALENDAR_ID
const API_KEY     = import.meta.env.VITE_GOOGLE_CALENDAR_API_KEY

const CATEGORY_TAGS = {
  '#fundraising': 'Fundraising',
  '#community':   'Community',
  '#enrichment':  'Enrichment',
  '#teacher':     'Teacher Support',
  '#governance':  'Governance',
  '#events':      'Events',
}

export function parseCategory(description) {
  if (!description) return 'Community'
  const lower = description.toLowerCase()
  for (const [tag, cat] of Object.entries(CATEGORY_TAGS)) {
    if (lower.includes(tag)) return cat
  }
  return 'Community'
}

/**
 * Google's all-day event end date is exclusive (day after the event ends).
 * Subtract one day so a single-day event shows no end date.
 */
export function parseEnd(endDate, startDate) {
  if (!endDate) return null
  const d = new Date(endDate + 'T00:00:00')
  d.setDate(d.getDate() - 1)
  const ymd = d.toISOString().slice(0, 10)
  return ymd === startDate ? null : ymd  // null if same day as start
}

/**
 * Slice an ISO date string (or dateTime) down to YYYY-MM-DD.
 */
function toYMD(s) { return s ? s.slice(0, 10) : null }

/**
 * Map one Google Calendar API event object into the hub's event shape
 * (the same shape `stores.js` holds and `events.js` merges/sorts).
 * Pure — no network, no config — so it's directly unit-testable.
 */
export function mapGCalEvent(ev) {
  const isAllDay = !!ev.start?.date
  const startYMD = toYMD(ev.start?.date || ev.start?.dateTime)
  const endRaw   = isAllDay
    ? parseEnd(toYMD(ev.end?.date), startYMD)
    : toYMD(ev.end?.dateTime)

  const desc = ev.description || ''
  return {
    id:          `gcal-${ev.id}`,
    title:       ev.summary || 'Untitled Event',
    date:        startYMD,
    endDate:     endRaw || null,
    category:    parseCategory(desc),
    status:      'Confirmed',
    lead:        '',
    location:    ev.location || '',
    budget:      0,
    description: desc.replace(/#\w+/g, '').trim(),
    recurring:   !!(ev.recurrence?.length),
    source:      'gcal',
  }
}

/**
 * Fetch upcoming events from the PTA Google Calendar.
 * Returns an empty array silently if credentials are not configured.
 */
export async function fetchGCalEvents() {
  if (!CALENDAR_ID || !API_KEY) return []

  const url = new URL(
    `https://www.googleapis.com/calendar/v3/calendars/${encodeURIComponent(CALENDAR_ID)}/events`
  )
  url.searchParams.set('key',          API_KEY)
  url.searchParams.set('orderBy',      'startTime')
  url.searchParams.set('singleEvents', 'true')
  url.searchParams.set('timeMin',      new Date().toISOString())
  url.searchParams.set('maxResults',   '100')

  const res = await fetch(url.toString())
  if (!res.ok) throw new Error(`Google Calendar API ${res.status}: ${await res.text()}`)

  const data = await res.json()
  return (data.items || [])
    .filter(ev => ev.status !== 'cancelled')
    .map(mapGCalEvent)
}
