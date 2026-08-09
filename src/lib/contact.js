/**
 * contact.js — how families reach the PTA, without publishing anyone's address.
 *
 * The privacy design, in one idea: **the website does not know the PTA's email
 * address.** Submissions go to Netlify Forms, which mails them to whatever
 * inbox is configured in the Netlify dashboard. Nothing to scrape, because
 * there's nothing here to scrape — and changing the destination inbox after a
 * board handoff is a dashboard setting, not a code change.
 *
 * Topics are roles, never people. A family writes to "Treasurer" without
 * needing to know who currently holds it, which means officer turnover costs
 * nothing and no individual's name is attached to an inbox.
 */

/** Must match the hidden form in index.html — that's what Netlify registers. */
export const FORM_NAME = 'pta-contact'

/** Honeypot field name, declared on the hidden form as netlify-honeypot. */
export const HONEYPOT_FIELD = 'bot-field'

/**
 * What a family can be writing about. Keys are stable (they appear in the
 * submission and can drive Netlify notification rules); labels are what people
 * actually read.
 */
export const CONTACT_TOPICS = [
  { key: 'general',    label: 'General question' },
  { key: 'volunteer',  label: 'Volunteering' },
  { key: 'membership', label: 'Membership & dues' },
  { key: 'events',     label: 'Events & calendar' },
  { key: 'committee',  label: 'A specific committee' },
  { key: 'financial',  label: 'Financial / treasurer' },
  { key: 'website',    label: 'Problem with this website' },
]

export const DEFAULT_TOPIC = 'general'

/** Human label for a topic key, falling back to the general label. */
export function topicLabel(key) {
  const topic = CONTACT_TOPICS.find(t => t.key === key)
  return (topic || CONTACT_TOPICS.find(t => t.key === DEFAULT_TOPIC)).label
}

/** Is `key` one we actually offer? Guards values arriving from the URL. */
export function isValidTopic(key) {
  return CONTACT_TOPICS.some(t => t.key === key)
}

/**
 * Read ?topic= and ?about= off a URL so other pages can deep-link into the
 * form pre-filled — e.g. About's committee cards link to
 * /contact?topic=committee&about=Garden%20Club. Unknown topics fall back
 * rather than putting arbitrary input into the form.
 */
export function topicFromSearch(search) {
  const params = new URLSearchParams(search || '')
  const topic  = params.get('topic')
  return {
    topic: isValidTopic(topic) ? topic : DEFAULT_TOPIC,
    about: (params.get('about') || '').slice(0, 100),
  }
}

/**
 * Netlify Forms expects a URL-encoded body, not JSON.
 * Skips empty values so blank optional fields don't clutter the notification.
 */
export function encodeFormBody(data) {
  return Object.entries(data)
    .filter(([, value]) => value !== undefined && value !== null && value !== '')
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(value)}`)
    .join('&')
}

/** Deliberately permissive — just enough to catch a typo, not to police addresses. */
export function looksLikeEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test((value || '').trim())
}

/**
 * Client-side validation. Returns a field->message map; empty means valid.
 * The real gate is Netlify's, but a family shouldn't have to round-trip to
 * find out they left the message blank.
 */
export function validate({ name, email, message }) {
  const errors = {}
  if (!(name || '').trim())    errors.name    = 'Please tell us your name.'
  if (!looksLikeEmail(email))  errors.email   = 'Please enter an email we can reply to.'
  if ((message || '').trim().length < 10) {
    errors.message = 'Please add a little more detail (at least 10 characters).'
  }
  return errors
}
