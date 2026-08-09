/**
 * Tests for routes.json — the shared route manifest.
 *
 * These are integrity checks, not logic tests. routes.json is consumed by two
 * Svelte shells AND by tools/screenshot.py; a malformed entry breaks the site
 * or silently drops a page from the screenshot run, and neither failure is
 * loud. Catching it here is cheap.
 */
import { describe, it, expect } from 'vitest'
import { routes, routesFor, allUrls } from './routes.js'

describe('routes manifest', () => {
  it('has both shells populated', () => {
    expect(routesFor('public').length).toBeGreaterThan(0)
    expect(routesFor('exec').length).toBeGreaterThan(0)
    expect(routesFor('public').length + routesFor('exec').length).toBe(routes.length)
  })

  it('gives every route the fields both consumers depend on', () => {
    for (const r of routes) {
      expect(r, `route ${r.id}`).toMatchObject({
        id:      expect.any(String),
        shell:   expect.stringMatching(/^(public|exec)$/),
        path:    expect.stringMatching(/^\//),
        url:     expect.stringMatching(/^\//),
        label:   expect.any(String),
        svgPath: expect.any(String),
      })
      expect(r.label.length, `route ${r.id} label`).toBeGreaterThan(0)
    }
  })

  it('keeps ids unique — the shells key their component maps off them', () => {
    const ids = routes.map(r => r.id)
    expect(new Set(ids).size).toBe(ids.length)
  })

  it('keeps absolute urls unique', () => {
    const urls = allUrls()
    expect(new Set(urls).size).toBe(urls.length)
  })

  it('derives exec urls from the /exec basepath', () => {
    for (const r of routesFor('exec')) {
      const expected = r.path === '/' ? '/exec' : `/exec${r.path}`
      expect(r.url, `route ${r.id}`).toBe(expected)
    }
  })

  it('leaves public urls equal to their paths (basepath is /)', () => {
    for (const r of routesFor('public')) {
      expect(r.url, `route ${r.id}`).toBe(r.path)
    }
  })

  it('marks exactly one index route per shell as exact', () => {
    for (const shell of ['public', 'exec']) {
      const exact = routesFor(shell).filter(r => r.exact)
      expect(exact.map(r => r.path), `${shell} exact routes`).toEqual(['/'])
    }
  })
})
