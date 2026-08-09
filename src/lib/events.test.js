/**
 * Tests for events.js — the merge/filter/format logic shared by /exec/events
 * and the public Calendar+Home pages. A regression here shows up on the
 * family-facing site, so these cover the boundaries, not just the happy path.
 */
import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest'
import {
  mergeEvents, upcomingEvents, groupByMonth,
  fmtDate, fmtMoney, daysUntil,
} from './events.js'

/** Minimal event factory — only the fields these helpers actually read. */
const ev = (title, date, extra = {}) => ({
  title, date, category: 'Community', ...extra,
})

describe('mergeEvents', () => {
  it('keeps both when nothing collides', () => {
    const merged = mergeEvents([ev('Fun Run', '2026-04-01')], [ev('Book Fair', '2026-05-02')])
    expect(merged.map(e => e.title)).toEqual(['Fun Run', 'Book Fair'])
  })

  it('drops the Google copy when title+date collide, so nothing double-lists', () => {
    const local = ev('Fun Run', '2026-04-01', { source: 'local' })
    const gcal  = ev('Fun Run', '2026-04-01', { source: 'gcal' })
    const merged = mergeEvents([local], [gcal])
    expect(merged).toHaveLength(1)
    expect(merged[0].source).toBe('local')  // local wins
  })

  it('matches titles case-insensitively', () => {
    const merged = mergeEvents([ev('Fun Run', '2026-04-01')], [ev('FUN RUN', '2026-04-01')])
    expect(merged).toHaveLength(1)
  })

  it('keeps a same-title event on a different date', () => {
    const merged = mergeEvents([ev('PTA Meeting', '2026-04-01')], [ev('PTA Meeting', '2026-05-01')])
    expect(merged).toHaveLength(2)
  })

  it('handles either side being empty', () => {
    expect(mergeEvents([], [ev('Book Fair', '2026-05-02')])).toHaveLength(1)
    expect(mergeEvents([ev('Fun Run', '2026-04-01')], [])).toHaveLength(1)
    expect(mergeEvents([], [])).toEqual([])
  })
})

describe('date-sensitive helpers', () => {
  // Pin "now" so today/tomorrow/past assertions can't drift with the calendar.
  beforeEach(() => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2026-04-15T09:30:00'))
  })
  afterEach(() => vi.useRealTimers())

  describe('upcomingEvents', () => {
    const all = [
      ev('Past',      '2026-04-01'),
      ev('Today',     '2026-04-15'),
      ev('Soon',      '2026-04-20', { category: 'Fundraising' }),
      ev('Later',     '2026-06-01'),
    ]

    it('includes today and excludes the past by default', () => {
      expect(upcomingEvents(all).map(e => e.title)).toEqual(['Today', 'Soon', 'Later'])
    })

    it('includes the past when asked', () => {
      expect(upcomingEvents(all, { includePast: true })).toHaveLength(4)
    })

    it('sorts soonest first regardless of input order', () => {
      const shuffled = [all[3], all[1], all[2]]
      expect(upcomingEvents(shuffled).map(e => e.title)).toEqual(['Today', 'Soon', 'Later'])
    })

    it('filters by category, with "All" meaning no filter', () => {
      expect(upcomingEvents(all, { category: 'Fundraising' }).map(e => e.title)).toEqual(['Soon'])
      expect(upcomingEvents(all, { category: 'All' })).toHaveLength(3)
    })

    it('combines the category filter with includePast', () => {
      const past = ev('Old Fundraiser', '2026-01-05', { category: 'Fundraising' })
      const result = upcomingEvents([...all, past], { category: 'Fundraising', includePast: true })
      expect(result.map(e => e.title)).toEqual(['Old Fundraiser', 'Soon'])
    })
  })

  describe('groupByMonth', () => {
    it('buckets upcoming events under a month label, in chronological order', () => {
      const grouped = groupByMonth([
        ev('June thing',  '2026-06-10'),
        ev('April thing', '2026-04-20'),
        ev('April other', '2026-04-25'),
      ])
      expect(grouped.map(([label]) => label)).toEqual(['April 2026', 'June 2026'])
      expect(grouped[0][1].map(e => e.title)).toEqual(['April thing', 'April other'])
    })

    it('drops past events entirely', () => {
      expect(groupByMonth([ev('Past', '2026-03-01')])).toEqual([])
    })
  })

  describe('daysUntil', () => {
    it('names today and tomorrow instead of counting', () => {
      expect(daysUntil('2026-04-15')).toBe('Today')
      expect(daysUntil('2026-04-16')).toBe('Tomorrow')
    })

    it('counts forward and backward', () => {
      expect(daysUntil('2026-04-20')).toBe('in 5d')
      expect(daysUntil('2026-04-10')).toBe('5d ago')
    })
  })
})

describe('formatters', () => {
  it('formats a YMD date without timezone slippage', () => {
    // Parsed as local midnight — a naive new Date('2026-04-15') would render
    // as the 14th in US timezones.
    expect(fmtDate('2026-04-15')).toBe('Wed, Apr 15')
  })

  it('returns empty string for a missing date', () => {
    expect(fmtDate('')).toBe('')
    expect(fmtDate(null)).toBe('')
    expect(fmtDate(undefined)).toBe('')
  })

  it('formats money with separators and an em dash for nothing', () => {
    expect(fmtMoney(1500)).toBe('$1,500')
    expect(fmtMoney(0)).toBe('—')
    expect(fmtMoney(undefined)).toBe('—')
  })
})
