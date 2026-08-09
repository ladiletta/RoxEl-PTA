/**
 * Tests for members.js — the grouping rules behind /exec/members and the
 * public Contact page. The alumni auto-demotion rule is the load-bearing one:
 * it's what keeps last year's board off the public officer list without
 * anyone remembering to edit a field.
 */
import { describe, it, expect } from 'vitest'
import { displayGroup, currentExecutiveBoard, initials, avatarColor } from './members.js'

const member = (over = {}) => ({
  firstName: 'Jane', lastName: 'Doe', committee: 'Executive Board', ...over,
})

describe('displayGroup', () => {
  it('demotes to Alumni when service history exists but nothing is current', () => {
    const m = member({ serviceHistory: [{ role: 'Treasurer', year: '2024-25', current: false }] })
    expect(displayGroup(m)).toBe('Alumni')
  })

  it('keeps someone on the Executive Board while any entry is current', () => {
    const m = member({
      serviceHistory: [
        { role: 'Secretary', year: '2025-26', current: false },
        { role: 'President', year: '2026-27', current: true },
      ],
    })
    expect(displayGroup(m)).toBe('Executive Board')
  })

  it('honors an explicit Alumni committee', () => {
    expect(displayGroup(member({ committee: 'Alumni' }))).toBe('Alumni')
  })

  it('buckets anyone else as Committee', () => {
    expect(displayGroup(member({ committee: 'Garden Club' }))).toBe('Committee')
    expect(displayGroup(member({ committee: undefined }))).toBe('Committee')
  })

  it('treats a missing or empty history as still-serving', () => {
    expect(displayGroup(member())).toBe('Executive Board')
    expect(displayGroup(member({ serviceHistory: [] }))).toBe('Executive Board')
  })
})

describe('currentExecutiveBoard', () => {
  it('returns only current board members', () => {
    const roster = [
      member({ firstName: 'Laura' }),
      member({ firstName: 'Old', serviceHistory: [{ year: '2023-24', current: false }] }),
      member({ firstName: 'Gardener', committee: 'Garden Club' }),
    ]
    expect(currentExecutiveBoard(roster).map(m => m.firstName)).toEqual(['Laura'])
  })

  it('returns an empty array for an empty roster', () => {
    expect(currentExecutiveBoard([])).toEqual([])
  })
})

describe('initials', () => {
  it('takes the first letter of each name, uppercased', () => {
    expect(initials({ firstName: 'laura', lastName: 'adiletta' })).toBe('LA')
  })

  it('falls back to ? when there is nothing to initial', () => {
    expect(initials({})).toBe('?')
    expect(initials({ firstName: '', lastName: '' })).toBe('?')
  })

  it('handles a one-sided name', () => {
    expect(initials({ firstName: 'Cher' })).toBe('C')
    expect(initials({ lastName: 'Prince' })).toBe('P')
  })
})

describe('avatarColor', () => {
  it('is deterministic for the same person', () => {
    const m = member({ firstName: 'Emily' })
    expect(avatarColor(m)).toBe(avatarColor(m))
  })

  it('always returns a real hex color, even with no first name', () => {
    for (const m of [member(), member({ firstName: '' }), {}]) {
      expect(avatarColor(m)).toMatch(/^#[0-9A-Fa-f]{6}$/)
    }
  })
})
