/**
 * events.js — Shared event helpers used by both /exec/events (internal, editable)
 * and the public Calendar/Home pages (read-only). Single source of truth for
 * merging local + Google Calendar events and formatting dates, so both surfaces
 * stay in sync without duplicating logic.
 */

export const CATEGORIES = ['Fundraising', 'Community', 'Events', 'Enrichment', 'Teacher Support', 'Governance']

export const catBadge = {
  Fundraising:      'badge-green',
  Community:        'badge-teal',
  Events:           'badge-blue',
  Enrichment:       'badge-purple',
  'Teacher Support':'badge-coral',
  Governance:       'badge-gold',
}

export const catColor = {
  Fundraising:      '#36B37E',
  Community:        '#00B8D9',
  Events:           '#0052CC',
  Enrichment:       '#6554C0',
  'Teacher Support':'#FF5630',
  Governance:       '#FF991F',
}

/**
 * Merge local hub events with Google Calendar events. Local events win on
 * duplicate title+date combos so there's no double-listing during a transition.
 */
export function mergeEvents(localEvents, gcalEvents) {
  const localKeys = new Set(localEvents.map(e => `${e.title.toLowerCase()}|${e.date}`))
  const deduped = gcalEvents.filter(e => !localKeys.has(`${e.title.toLowerCase()}|${e.date}`))
  return [...localEvents, ...deduped]
}

/** Events today or later, optionally filtered by category, soonest first. */
export function upcomingEvents(allEvents, { category = 'All', includePast = false } = {}) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)

  return allEvents
    .filter(e => {
      const d = new Date(e.date + 'T00:00:00')
      return includePast ? true : d >= today
    })
    .filter(e => category === 'All' || e.category === category)
    .sort((a, b) => new Date(a.date) - new Date(b.date))
}

/** Group upcoming events by month label for a monthly calendar view. */
export function groupByMonth(allEvents) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const map = {}
  allEvents
    .filter(e => new Date(e.date + 'T00:00:00') >= today)
    .sort((a, b) => new Date(a.date) - new Date(b.date))
    .forEach(e => {
      const d = new Date(e.date + 'T00:00:00')
      const key = d.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })
      if (!map[key]) map[key] = []
      map[key].push(e)
    })
  return Object.entries(map)
}

export const fmtDate = (d) =>
  d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }) : ''

export const fmtMoney = (n) => (n > 0 ? '$' + n.toLocaleString() : '—')

export function daysUntil(d) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const diff = Math.ceil((new Date(d + 'T00:00:00') - today) / 86400000)
  if (diff === 0) return 'Today'
  if (diff === 1) return 'Tomorrow'
  if (diff < 0) return `${-diff}d ago`
  return `in ${diff}d`
}
