---
name: run
description: Launch, build, and visually verify the RoxEl PTA site (public site + /exec hub) locally.
---

# Running the RoxEl PTA site

This project is a Svelte 4 + Vite 5 static site with two sections sharing one
build: the public site (`/`, `/calendar`, `/volunteer`, `/dues`, `/contact`)
and the internal board hub (`/exec/*`). No backend, no database — see the
Integration Policy in `README.md` before adding any new data-storing feature.

## Prerequisites

Node isn't installed globally — it's managed via nvm. Load it once per shell:

```bash
export NVM_DIR="$HOME/.nvm" && . "$NVM_DIR/nvm.sh"
```

## Dev server

```bash
cd ~/Projects/PTA
npm run dev        # → http://localhost:5173, opens automatically
```

Click through both the public routes and `/exec/*` routes after any routing
or shell change — nested `svelte-routing` (`App.svelte` → `ExecShell.svelte` /
`PublicShell.svelte`) is the highest-risk part of this codebase to regress.

## Production build (what Netlify actually serves)

```bash
npm run build              # → dist/
npm run preview -- --port 4173   # serves dist/ locally with SPA fallback
```

Always verify against `npm run preview`, not just `npm run dev` — it's the
closest local approximation of the real Netlify deploy (see `netlify.toml`).

## Visual verification (screenshots)

`tools/screenshot.py` drives a headless Chromium (Playwright) through every
route and saves full-page PNGs — use this instead of manually eyeballing the
dev server, especially after CSS/brand or layout changes.

```bash
source venv/bin/activate   # first time: pip install -r tools/requirements.txt
python tools/screenshot.py --url http://localhost:4173 --out screenshots
```

Options: `--page <name>` for a single route (see `ROUTES` in the script),
`--width <px>` to check a mobile breakpoint (the shared `Sidebar.svelte`
collapses to a hamburger drawer at 720px — worth checking after nav changes).

**When you add a new route**, add it to the `ROUTES` list in
`tools/screenshot.py` so it's covered automatically next time.
