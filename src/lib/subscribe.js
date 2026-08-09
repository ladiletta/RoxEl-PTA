/**
 * subscribe.js — "add every PTA event to your own calendar" links.
 *
 * Google publishes a free iCal feed for any calendar set to public, so a
 * one-tap subscription needs no backend, no generated .ics file, and no new
 * service — just the calendar id we already build the site with. See README ->
 * Integration Policy.
 *
 * Subscribing is not the same as downloading. These URLs point at a live feed,
 * so events the board adds later show up in a family's calendar on their own.
 *
 * The calendar id is the PTA's shared inbox, which the board decided on
 * 2026-08-09 is fine to publish (README -> Protecting Emails and Privacy). The
 * URL still never gets rendered as visible text, for the plainer reason that a
 * feed URL is not something anyone wants to read — it belongs in an href.
 */

const CALENDAR_ID = import.meta.env.VITE_GOOGLE_CALENDAR_ID

/** The feed path Google serves for a public calendar, id percent-encoded. */
function feedPath(calendarId) {
  return `calendar.google.com/calendar/ical/${encodeURIComponent(calendarId)}/public/basic.ics`
}

/** True when a calendar id is present and not just whitespace. */
function configured(calendarId) {
  return typeof calendarId === 'string' && calendarId.trim().length > 0
}

/**
 * https:// feed URL — the one to paste into Outlook, Fantastical, or anything
 * that asks for a calendar address. Null when the calendar isn't configured.
 */
export function icsUrl(calendarId) {
  if (!configured(calendarId)) return null
  return `https://${feedPath(calendarId.trim())}`
}

/**
 * Same feed, webcal:// scheme. Identical bytes on the wire, but the scheme is
 * what makes a phone hand the link to Apple Calendar / Outlook and offer to
 * subscribe, instead of downloading a text file the family has to figure out.
 */
export function webcalUrl(calendarId) {
  if (!configured(calendarId)) return null
  return `webcal://${feedPath(calendarId.trim())}`
}

/**
 * Google's own "add this calendar" screen. Google Calendar users get a better
 * result here than from the feed URL — it adds the calendar directly rather
 * than creating a duplicate subscribed copy.
 */
export function googleAddUrl(calendarId) {
  if (!configured(calendarId)) return null
  return `https://calendar.google.com/calendar/u/0/r?cid=${encodeURIComponent(calendarId.trim())}`
}

/**
 * All three links, or null when there's no calendar configured — the same
 * "degrade to silence" contract as fetchGCalEvents() returning []. Callers
 * check for null and render nothing rather than offering broken links.
 */
export function subscribeLinks(calendarId = CALENDAR_ID) {
  if (!configured(calendarId)) return null
  return {
    ics:    icsUrl(calendarId),
    webcal: webcalUrl(calendarId),
    google: googleAddUrl(calendarId),
  }
}
