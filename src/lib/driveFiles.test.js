/**
 * Tests for driveFiles.js — reading a public Google Drive folder with a plain
 * API key (no OAuth). The failure mode worth guarding here is the same one
 * gcal.js already guards: silently returning [] is correct when the feature
 * isn't configured yet, but wrong the moment it should be live — so every
 * "is it configured" branch is pinned on both sides.
 */
import { describe, it, expect, afterEach, vi } from 'vitest'
import {
  fileKind, fileIcon, mapDriveFile,
  schoolYear, toDocumentRecord, mergeDriveDocuments,
} from './driveFiles.js'

/** A Drive API file resource, a PDF by default. */
const driveFile = (over = {}) => ({
  id: 'file123',
  name: 'January Minutes.pdf',
  mimeType: 'application/pdf',
  webViewLink: 'https://drive.google.com/file/d/file123/view',
  modifiedTime: '2026-01-15T14:30:00.000Z',
  size: '48213',
  ...over,
})

describe('fileKind', () => {
  it('recognizes a folder', () => {
    expect(fileKind('application/vnd.google-apps.folder')).toBe('folder')
  })

  it('recognizes a PDF', () => {
    expect(fileKind('application/pdf')).toBe('pdf')
  })

  it('recognizes a native Google Doc/Sheet/Slide as one bucket', () => {
    expect(fileKind('application/vnd.google-apps.document')).toBe('google-doc')
    expect(fileKind('application/vnd.google-apps.spreadsheet')).toBe('google-doc')
  })

  it('falls back to a generic file for anything else', () => {
    expect(fileKind('image/png')).toBe('file')
    expect(fileKind(undefined)).toBe('file')
  })
})

describe('fileIcon', () => {
  it('has a distinct icon for the common kinds', () => {
    const icons = new Set([
      fileIcon('application/vnd.google-apps.folder'),
      fileIcon('application/pdf'),
      fileIcon('application/vnd.google-apps.document'),
      fileIcon('application/vnd.google-apps.spreadsheet'),
    ])
    expect(icons.size).toBe(4)
  })

  it('never returns nothing, even for an unknown mime type', () => {
    expect(fileIcon('application/x-mystery')).toBeTruthy()
  })
})

describe('mapDriveFile', () => {
  it('maps the fields the UI needs', () => {
    const mapped = mapDriveFile(driveFile())
    expect(mapped).toEqual({
      id: 'file123',
      name: 'January Minutes.pdf',
      kind: 'pdf',
      icon: '📄',
      url: 'https://drive.google.com/file/d/file123/view',
      modified: '2026-01-15',
      size: 48213,
    })
  })

  it('falls back to a constructed URL when webViewLink is missing', () => {
    const mapped = mapDriveFile(driveFile({ webViewLink: undefined }))
    expect(mapped.url).toBe('https://drive.google.com/file/d/file123/view')
  })

  it('leaves modified and size null rather than crashing when absent', () => {
    const mapped = mapDriveFile(driveFile({ modifiedTime: undefined, size: undefined }))
    expect(mapped.modified).toBeNull()
    expect(mapped.size).toBeNull()
  })

  it('coerces the API’s string size into a number', () => {
    expect(mapDriveFile(driveFile({ size: '1024' })).size).toBe(1024)
  })
})

describe('schoolYear', () => {
  it('treats July as the start of the next school year', () => {
    expect(schoolYear('2026-07-01')).toBe('2026-27')
  })

  it('treats June as the end of the current school year', () => {
    expect(schoolYear('2026-06-30')).toBe('2025-26')
  })

  it('rolls the trailing year past 99 correctly', () => {
    expect(schoolYear('2099-08-01')).toBe('2099-00')
  })

  it('returns null for a missing or unparseable date', () => {
    expect(schoolYear(null)).toBeNull()
    expect(schoolYear('')).toBeNull()
    expect(schoolYear('not-a-date')).toBeNull()
  })
})

describe('toDocumentRecord', () => {
  it('maps a Drive file into the Documents page shape', () => {
    const record = toDocumentRecord(mapDriveFile(driveFile()))
    expect(record).toEqual({
      id: 'drive-file123',
      title: 'January Minutes.pdf',
      category: 'Other',
      date: '2026-01-15',
      url: 'https://drive.google.com/file/d/file123/view',
      notes: 'Synced from Google Drive',
      year: '2025-26',
      source: 'drive',
    })
  })

  it('prefixes the id so it can never collide with a hand-entered Date.now() id', () => {
    expect(toDocumentRecord(mapDriveFile(driveFile())).id).toMatch(/^drive-/)
  })
})

describe('mergeDriveDocuments', () => {
  const local = [{ id: 1, title: 'Bylaws', url: 'https://example.org/bylaws.pdf', category: 'Governance' }]

  it('appends Drive files not already present locally', () => {
    const merged = mergeDriveDocuments(local, [mapDriveFile(driveFile())])
    expect(merged).toHaveLength(2)
    expect(merged[1].source).toBe('drive')
  })

  it('does not duplicate a file a board member already pasted in by hand', () => {
    const alreadyPasted = [{
      id: 2, title: 'January Minutes (already added)',
      url: 'https://drive.google.com/file/d/file123/view',
    }]
    const merged = mergeDriveDocuments(alreadyPasted, [mapDriveFile(driveFile())])
    expect(merged).toHaveLength(1)
  })

  it('matches URLs regardless of a trailing slash or case', () => {
    const alreadyPasted = [{ id: 2, title: 'x', url: 'HTTPS://drive.google.com/file/d/file123/view/' }]
    const merged = mergeDriveDocuments(alreadyPasted, [mapDriveFile(driveFile())])
    expect(merged).toHaveLength(1)
  })

  it('excludes sub-folders — a folder is not an openable document', () => {
    const merged = mergeDriveDocuments([], [
      mapDriveFile(driveFile({ id: 'f1', mimeType: 'application/vnd.google-apps.folder' })),
    ])
    expect(merged).toHaveLength(0)
  })

  it('leaves local documents untouched when Drive has nothing new', () => {
    expect(mergeDriveDocuments(local, [])).toEqual(local)
  })
})

describe('fetchDriveFiles', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.unstubAllEnvs()
    vi.resetModules()
  })

  async function loadDrive({ key = 'test-key', folder = 'folder123' } = {}) {
    vi.resetModules()
    vi.stubEnv('VITE_GOOGLE_DRIVE_API_KEY', key)
    vi.stubEnv('VITE_GOOGLE_DRIVE_PUBLIC_FOLDER_ID', folder)
    return import('./driveFiles.js')
  }

  it('returns [] without calling fetch when the API key is missing', async () => {
    const fetchSpy = vi.fn()
    vi.stubGlobal('fetch', fetchSpy)
    const { fetchDriveFiles } = await loadDrive({ key: '' })
    expect(await fetchDriveFiles()).toEqual([])
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('returns [] without calling fetch when the folder id is missing', async () => {
    const fetchSpy = vi.fn()
    vi.stubGlobal('fetch', fetchSpy)
    const { fetchDriveFiles } = await loadDrive({ folder: '' })
    expect(await fetchDriveFiles()).toEqual([])
    expect(fetchSpy).not.toHaveBeenCalled()
  })

  it('scopes the query to the configured folder and excludes trashed files', async () => {
    let requested
    vi.stubGlobal('fetch', vi.fn(async (url) => {
      requested = url
      return { ok: true, json: async () => ({ files: [] }) }
    }))
    const { fetchDriveFiles } = await loadDrive({ folder: 'abc123' })
    await fetchDriveFiles()

    const q = new URL(requested).searchParams.get('q')
    expect(q).toBe("'abc123' in parents and trashed = false")
  })

  it('maps every returned file through mapDriveFile', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ({
      ok: true, json: async () => ({ files: [driveFile()] }),
    })))
    const { fetchDriveFiles } = await loadDrive()
    const files = await fetchDriveFiles()
    expect(files).toHaveLength(1)
    expect(files[0].kind).toBe('pdf')
  })

  it('throws with the response body on a non-ok response', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => ({
      ok: false, status: 403, text: async () => 'API key restricted to another site',
    })))
    const { fetchDriveFiles } = await loadDrive()
    await expect(fetchDriveFiles()).rejects.toThrow(/403.*restricted/)
  })
})
