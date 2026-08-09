/**
 * Tests for contact.js — the contact form's logic.
 *
 * The privacy guarantee lives here as much as anywhere: this module is what
 * lets the site collect a message without ever knowing the PTA's address. The
 * first test pins that down, because it's the property most likely to be
 * quietly undone by a future "just add a mailto" change.
 */
import { describe, it, expect } from 'vitest'
import {
  CONTACT_TOPICS, DEFAULT_TOPIC, FORM_NAME,
  topicLabel, isValidTopic, topicFromSearch, encodeFormBody,
  looksLikeEmail, validate,
} from './contact.js'

describe('the module publishes no address', () => {
  it('contains no email address anywhere in its exported data', () => {
    const serialized = JSON.stringify({ CONTACT_TOPICS, DEFAULT_TOPIC, FORM_NAME })
    expect(serialized).not.toMatch(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/)
  })
})

describe('topics', () => {
  it('offers a general option and uses it as the default', () => {
    expect(isValidTopic(DEFAULT_TOPIC)).toBe(true)
  })

  it('keeps topic keys unique', () => {
    const keys = CONTACT_TOPICS.map(t => t.key)
    expect(new Set(keys).size).toBe(keys.length)
  })

  it('labels a known topic', () => {
    expect(topicLabel('volunteer')).toBe('Volunteering')
  })

  it('falls back to the general label for anything unknown', () => {
    expect(topicLabel('nonsense')).toBe(topicLabel(DEFAULT_TOPIC))
    expect(topicLabel(undefined)).toBe(topicLabel(DEFAULT_TOPIC))
  })
})

describe('topicFromSearch', () => {
  it('reads a valid topic and subject out of a query string', () => {
    expect(topicFromSearch('?topic=committee&about=Garden%20Club')).toEqual({
      topic: 'committee', about: 'Garden Club',
    })
  })

  it('ignores an unknown topic rather than passing it through', () => {
    expect(topicFromSearch('?topic=../../etc/passwd').topic).toBe(DEFAULT_TOPIC)
  })

  it('truncates an overlong subject so a crafted link cannot stuff the form', () => {
    const long = 'x'.repeat(500)
    expect(topicFromSearch(`?topic=general&about=${long}`).about).toHaveLength(100)
  })

  it('handles an empty or missing query string', () => {
    expect(topicFromSearch('')).toEqual({ topic: DEFAULT_TOPIC, about: '' })
    expect(topicFromSearch(undefined)).toEqual({ topic: DEFAULT_TOPIC, about: '' })
  })
})

describe('encodeFormBody', () => {
  it('produces the url-encoded body Netlify Forms expects', () => {
    expect(encodeFormBody({ 'form-name': 'pta-contact', topic: 'general' }))
      .toBe('form-name=pta-contact&topic=general')
  })

  it('escapes values that would otherwise break the body', () => {
    expect(encodeFormBody({ message: 'a&b=c d' })).toBe('message=a%26b%3Dc%20d')
  })

  it('drops empty fields so blank optionals do not clutter the notification', () => {
    expect(encodeFormBody({ a: '1', about: '', b: undefined, c: null }))
      .toBe('a=1')
  })
})

describe('looksLikeEmail', () => {
  it.each(['a@b.co', 'first.last+tag@sub.example.org'])('accepts %s', (value) => {
    expect(looksLikeEmail(value)).toBe(true)
  })

  it.each(['', '   ', 'nope', 'a@b', 'a b@c.com', undefined])('rejects %s', (value) => {
    expect(looksLikeEmail(value)).toBe(false)
  })
})

describe('validate', () => {
  const valid = { name: 'Ann', email: 'ann@example.com', message: 'Hello there, I have a question.' }

  it('passes a complete submission', () => {
    expect(validate(valid)).toEqual({})
  })

  it('requires a name', () => {
    expect(validate({ ...valid, name: '  ' })).toHaveProperty('name')
  })

  it('requires a repliable email', () => {
    expect(validate({ ...valid, email: 'not-an-email' })).toHaveProperty('email')
  })

  it('requires a message with some substance', () => {
    expect(validate({ ...valid, message: 'hi' })).toHaveProperty('message')
  })

  it('reports every problem at once rather than one at a time', () => {
    expect(Object.keys(validate({ name: '', email: '', message: '' })).sort())
      .toEqual(['email', 'message', 'name'])
  })
})
