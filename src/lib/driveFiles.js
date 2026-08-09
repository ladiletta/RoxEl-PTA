/**
 * driveFiles.js — Reads files from a public PTA Google Drive folder.
 *
 * Same shape as gcal.js on purpose: a public API key (no OAuth, no sign-in,
 * no consent screen) reading a folder that's been explicitly shared as
 * "Anyone with the link — Viewer." That's the whole integration. If either
 * env var is missing, this returns [] silently — a page that renders it
 * degrades to whatever it showed before Drive was configured, the same
 * contract fetchGCalEvents() and subscribeLinks() already keep.
 *
 * Requirements:
 *   1. The target Drive folder must be shared "Anyone with the link: Viewer".
 *      Only put files there the board has deliberately decided are public —
 *      see README -> Protecting Emails and Privacy.
 *   2. Set VITE_GOOGLE_DRIVE_API_KEY and VITE_GOOGLE_DRIVE_PUBLIC_FOLDER_ID
 *      in .env. The key should be restricted (Google Cloud Console ->
 *      Credentials -> API restrictions: Google Drive API only; Application
 *      restrictions: Websites -> this site's origin).
 */

const API_KEY   = import.meta.env.VITE_GOOGLE_DRIVE_API_KEY
const FOLDER_ID = import.meta.env.VITE_GOOGLE_DRIVE_PUBLIC_FOLDER_ID

// Google's mime types for things that aren't real downloadable files —
// folders and Drive-native docs open in a viewer instead of downloading.
const FOLDER_MIME = 'application/vnd.google-apps.folder'

const ICONS = {
  'application/vnd.google-apps.document':     '📝',
  'application/vnd.google-apps.spreadsheet':  '📊',
  'application/vnd.google-apps.presentation': '📽️',
  'application/pdf':                          '📄',
  folder:                                     '📁',
}

/** A plain-language kind for display, independent of the raw mime type. */
export function fileKind(mimeType) {
  if (mimeType === FOLDER_MIME) return 'folder'
  if (mimeType === 'application/pdf') return 'pdf'
  if (mimeType?.startsWith('application/vnd.google-apps.')) return 'google-doc'
  return 'file'
}

/** Small icon for a mime type, defaulting to a generic document. */
export function fileIcon(mimeType) {
  return ICONS[mimeType] ?? (mimeType === FOLDER_MIME ? ICONS.folder : '📄')
}

/**
 * Map one Drive API file resource into the hub's display shape.
 * Pure — no network, no config — so it's directly unit-testable.
 */
export function mapDriveFile(f) {
  return {
    id:       f.id,
    name:     f.name,
    kind:     fileKind(f.mimeType),
    icon:     fileIcon(f.mimeType),
    url:      f.webViewLink || `https://drive.google.com/file/d/${f.id}/view`,
    modified: f.modifiedTime ? f.modifiedTime.slice(0, 10) : null,
    size:     f.size ? Number(f.size) : null,
  }
}

/**
 * Which school year a date falls in, in the "2025-26" shape the Documents
 * page already uses (see `blankDoc` in src/routes/exec/Documents.svelte).
 * A PTA's year runs summer to summer, not January to January, so July is
 * treated as the start of the next one.
 */
export function schoolYear(dateStr) {
  if (!dateStr) return null
  const d = new Date(dateStr + 'T00:00:00')
  if (Number.isNaN(d.getTime())) return null
  const startYear = d.getMonth() >= 6 ? d.getFullYear() : d.getFullYear() - 1
  return `${startYear}-${String((startYear + 1) % 100).padStart(2, '0')}`
}

/**
 * Map a Drive file into the same shape the Documents page's own store holds
 * (`documents` in stores.js), the way mapGCalEvent() gives gcal.js's output
 * the shape events.js already merges and sorts. `source: 'drive'` mirrors
 * mapGCalEvent's `source: 'gcal'` — it's what the page uses to grey out
 * delete/edit for something that isn't actually in local storage to edit.
 */
export function toDocumentRecord(file) {
  return {
    id:       `drive-${file.id}`,
    title:    file.name,
    category: 'Other',
    date:     file.modified,
    url:      file.url,
    notes:    'Synced from Google Drive',
    year:     schoolYear(file.modified),
    source:   'drive',
  }
}

/** Normalize a URL for de-duplication: trimmed, no trailing slash, lowercased. */
function normalizeUrl(url) {
  return (url || '').trim().replace(/\/+$/, '').toLowerCase()
}

/**
 * Combine hand-entered documents with live Drive records, local wins.
 *
 * The collision this guards against is different from mergeEvents' — a board
 * member may have already pasted a Drive link into a document by hand, before
 * this sync existed. Without de-duping by URL, that file would show up twice
 * the moment Drive sync switched on. Matches on the *file* URL, not the
 * Documents page's `doc.url`-as-primary-key styling, but they're the same
 * field.
 */
export function mergeDriveDocuments(local, driveFiles) {
  const localUrls = new Set(local.map(d => normalizeUrl(d.url)).filter(Boolean))
  const synced = driveFiles
    .filter(f => f.kind !== 'folder')          // a folder isn't an openable document
    .map(toDocumentRecord)
    .filter(d => !localUrls.has(normalizeUrl(d.url)))
  return [...local, ...synced]
}

/**
 * Fetch every file directly inside the configured public folder (not
 * recursive — a sub-folder shows up as one entry, not flattened).
 * Returns an empty array silently if credentials are not configured.
 */
export async function fetchDriveFiles() {
  if (!API_KEY || !FOLDER_ID) return []

  const url = new URL('https://www.googleapis.com/drive/v3/files')
  url.searchParams.set('key', API_KEY)
  url.searchParams.set('q', `'${FOLDER_ID}' in parents and trashed = false`)
  url.searchParams.set('fields', 'files(id,name,mimeType,webViewLink,modifiedTime,size)')
  url.searchParams.set('orderBy', 'folder,name')

  const res = await fetch(url.toString())
  if (!res.ok) throw new Error(`Google Drive API ${res.status}: ${await res.text()}`)

  const data = await res.json()
  return (data.files || []).map(mapDriveFile)
}
