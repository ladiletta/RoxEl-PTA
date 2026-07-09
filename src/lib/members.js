/**
 * members.js — Shared member-directory helpers used by /exec/members (full
 * CRUD directory) and the public Contact page (read-only officer list).
 */

const AVATAR_COLORS = ['#123C61', '#36B37E', '#FF5630', '#FF991F', '#6554C0', '#00B8D9', '#FF7AB2', '#172B4D']

/**
 * Alumni = has serviceHistory with zero current entries (automatic demotion).
 * Executive Board = committee field is 'Executive Board' and has a current role.
 * Everyone else = Committee bucket.
 */
export function displayGroup(m) {
  const history = m.serviceHistory || []
  if (history.length > 0 && !history.some(e => e.current)) return 'Alumni'
  if (m.committee === 'Alumni') return 'Alumni'
  if (m.committee === 'Executive Board') return 'Executive Board'
  return 'Committee'
}

/** Current Executive Board members, for public display. */
export function currentExecutiveBoard(allMembers) {
  return allMembers.filter(m => displayGroup(m) === 'Executive Board')
}

export function initials(m) {
  return `${(m.firstName || '')[0] || ''}${(m.lastName || '')[0] || ''}`.toUpperCase() || '?'
}

export function avatarColor(m) {
  return AVATAR_COLORS[((m.firstName || '').charCodeAt(0) || 0) % AVATAR_COLORS.length]
}
