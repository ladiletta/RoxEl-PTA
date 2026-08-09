---
name: run
description: Launch, build, test, and visually verify the RoxEl PTA site (public site + /exec hub) locally.
---

# Running the RoxEl PTA site

This project is a Svelte 4 + Vite 5 static site with two sections sharing one
build: the public site (`/`, `/calendar`, `/volunteer`, `/dues`, `/about`,
`/contact`) and the internal board hub (`/exec/*`). See the Integration Policy
in `README.md` before adding any feature that stores data or needs a backend.

**Prefer `blam` over raw npm commands** — it loads nvm, installs missing
dependencies, and is what a board member without an AI assistant uses. Every
command below has a `blam` form; use it so the documented path stays the
tested path.

## Prerequisites

Node isn't installed globally — it's managed via nvm. `blam` loads it for you.
Only needed when calling npm directly:

```bash
export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh"
```

## Dev server

```bash
blam dev        # → http://localhost:5173, opens automatically
```

Click through both the public routes and `/exec/*` routes after any routing or
shell change — nested `svelte-routing` (`App.svelte` → `ExecShell.svelte` /
`PublicShell.svelte`) is the highest-risk part of this codebase to regress.

## Production build (what Netlify actually serves)

```bash
blam preview    # builds, then serves dist/ at :4173 with SPA fallback
```

Always verify against `preview`, not just `dev` — it's the closest local
approximation of the real Netlify deploy (see `netlify.toml`).

## Tests

```bash
blam test       # Vitest (src/lib/*.test.js) + pytest (tools/tests/)
blam preflight  # check + test + build — the gate before pushing
```

Add a test alongside any logic you add: `src/lib/*.test.js` for site logic,
`tools/tests/` for tool logic. See README → Testing.

## Visual verification (screenshots)

`tools/screenshot.py` drives headless Chromium through every route and saves
full-page PNGs. It manages its own preview server, so this is one command:

```bash
blam shots                    # desktop
blam shots --viewport both    # desktop + mobile (390px — checks the drawer nav)
blam shots --page calendar    # one page, by its id in src/lib/routes.json
open screenshots/index.html   # contact sheet: every page in one tab
```

Use this instead of manually eyeballing the dev server, especially after
CSS/brand or layout changes. The shared `Sidebar.svelte` collapses to a
hamburger drawer under 720px, so check mobile after any nav change.

**When you add a new route**, add it to `src/lib/routes.json`. Both shells and
the screenshot run read that one manifest, so there's no separate list to keep
in sync — and `src/lib/routes.test.js` will fail if the entry is malformed.
