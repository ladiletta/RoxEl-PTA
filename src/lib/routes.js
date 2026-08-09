/**
 * routes.js — thin accessor over routes.json, the single source of truth for
 * every page in the app.
 *
 * Both shells (PublicShell/ExecShell) build their sidebar nav AND their
 * <Route> list from here, and tools/screenshot.py reads the same JSON, so a
 * new page can't end up navigable-but-unscreenshotted (or vice versa).
 *
 * The JSON — not this file — is the thing to edit. See routes.json's _comment
 * for the field meanings.
 */
import manifest from './routes.json'

export const routes = manifest.routes

/** Routes belonging to one shell, in sidebar order. */
export function routesFor(shell) {
  return routes.filter(r => r.shell === shell)
}

/** Absolute URLs for every page — screenshots, sitemaps, link audits. */
export function allUrls() {
  return routes.map(r => r.url)
}
