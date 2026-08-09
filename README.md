# Roxboro Elementary PTA — Public Site + Operations Hub

> A public-facing PTA website (calendar, volunteering, dues, contact) **and** a browser-based board operations suite — one static site, two audiences, no backend.

**Three audiences, one README:**
- 📱 **Not-so-techy PTA admin?** Read [Using the Site](#using-the-site), [Using the Python Tools](#using-the-python-tools), and [Using blam (No AI Needed)](#using-blam-no-ai-needed) — that last one runs/checks the site with one command, no AI assistant required.
- 💻 **Developer / tech lead?** Start at [Tech Stack](#tech-stack) then [First-Time Setup](#first-time-setup).
- 🤖 **Claude (AI assistant)?** Read the [Integration Policy](#integration-policy--no-database-rule) before proposing any new feature. Keep this README current as the authoritative prompt reference for the project — update it whenever the architecture, tools, policies, or integrations change, and keep it under ~2000 lines (see [Keeping This README Current](#keeping-this-readme-current)). There's a project skill at `.claude/skills/run.md` covering how to launch/build/screenshot-verify the site — keep it in sync with `tools/screenshot.py`'s route list. There's also `.claude/skills/blam.md` — when a message says "blam" or `/blam`, pick one scoped item off the open-tasks backlog ([Before Real Launch](#before-real-launch) / [Possible Future Enhancements](#possible-future-enhancements)), implement it, and close out per that skill's instructions.

The full executive transition guide (roles, programs, annual calendar, handoff checklist) lives inside the app at **`/exec/guide`** — it pulls live data from the hub so it always reflects the current board and open projects.

---

## Public Site vs. `/exec`

This is one Vite build serving two audiences at different paths — see [Routing Architecture](#routing-architecture) for how.

| | **Public site** (`/`) | **`/exec`** (board hub) |
|---|---|---|
| Audience | Families, prospective volunteers | Board members |
| Content | Home, Calendar, Volunteer, Pay Dues, About, Contact/Help | Dashboard, Projects, Events, Documents, Budget, Members, Ops Guide |
| Data | Same `stores.js` + live Google Calendar sync, read-only presentation | Full CRUD (localStorage) |
| Access | Linked from nowhere *but* public — no auth exists anywhere in this app | Not linked from public nav; `robots.txt` + `noindex` keep it out of search engines. **This is obscurity, not security** — don't put anything in `/exec` you wouldn't want a guessed URL to expose. |
| Brand | CHUH Tigers black/gold + navy accent (see [Design System](#design-system)) | Same shell/brand; internal data-viz badge colors (category/status pills) are intentionally left as the original Atlassian-style palette for scanability |

**DRY by design:** both sides pull from the same `src/lib/stores.js` (projects, events, members, committees, budget) and the same `src/lib/gcal.js` live Calendar sync — there is one source of truth, just two presentations. Shared UI lives in `src/lib/components/` (`Sidebar.svelte`, `EventCard.svelte`) and shared logic in `src/lib/events.js` / `src/lib/members.js`.

---

## Integration Policy — No Database Rule

> **For Claude and future developers:** Read this section before proposing any new feature. It is a binding architectural constraint, not a preference.

### The Principle

This hub is a **static site with no backend and no database.** That is a permanent constraint, not a temporary limitation. All persistent state lives in browser `localStorage`, third-party SaaS platforms, or flat files on disk. No new feature may require a server, a database, a cloud function, or any hosted compute.

When a workflow need arises (sign-ups, mailings, surveys, payments, scheduling), the answer is always:
1. **Find the free SaaS tool** that already solves it
2. **Connect to it via API** using a Python tool, or embed/link it in the hub
3. **Never build what a free platform already does**

### Whose Account? The PTA's, Not an Individual's

**Standing order:** wherever a free API/SaaS integration is possible, use the **PTA's own Gmail/Google Workspace account** — never a board member's personal account — for credentials, OAuth consent, and data ownership (calendars, Drive folders, Sheets, Forms).

This makes the hub portable across board turnover (next year's board can't manage what they don't own) and replicable for other PTAs/organizations who want to reuse this pattern. It's the same free-SaaS-over-custom-infra instinct as the no-database rule above, applied one level deeper: free SaaS *under the org's own identity*, not an individual's.

- Google Calendar sync, Drive integration, and any future Sheets/Forms integration → PTA account, not personal
- Setup instructions in this README are written as "signed in as the PTA Gmail" for this reason — keep new instructions consistent
- If a future login/auth feature is ever built (see [Possible Future Enhancements](#possible-future-enhancements)), it should also be gated to the PTA's Google account/domain, not an individual's

### Need → Free Tool Map

This is the canonical lookup table. Check it first. If a need maps here, use the mapped tool — do not propose custom code that replaces it.

| Workflow need | Free platform | Integration method |
|---------------|--------------|-------------------|
| Volunteer sign-ups | **SignUpGenius** (free tier) | Link from hub; export roster CSV → `roster_import.py` |
| Email newsletters & campaigns | **Brevo** (300 emails/day free) | Brevo REST API via Python tool; manage list in Brevo, not in hub |
| Contact / mailing list | **Brevo** or **Google Sheets** | Brevo contacts API or Sheets API; never store PII in localStorage |
| Event RSVPs | **Google Forms** → Sheets | Google Sheets API pulls responses; embed Form link in hub |
| Surveys & feedback | **Google Forms** | Google Sheets API or CSV export |
| Fundraiser payments | **GiveBacks** (already in use) | Export CSV → `fundraiser_tracker.py` |
| Donation/payment collection | **GiveBacks** or **PayPal.me** | Link in hub; CSV export for reporting |
| Document storage & sharing | **Google Drive** (already in use) | Google Drive API (OAuth already configured) |
| Calendar sync to external apps | **Google Calendar** (already in use) | Public GCal + browser API key → live sync in Events page (`src/lib/gcal.js`) |
| Volunteer scheduling | **SignUpGenius** or **Google Forms** | Export → Python tool; display summary in hub |
| Appointment booking | **Calendly** (free tier) | Embed link in hub; Calendly v2 API for roster pull |
| SMS / text blasts | **SimpleTexting** free trial or school district system | Out of scope for this hub — use school communication channels |
| Membership dues collection | **GiveBacks** | Export → `roster_import.py` to confirm paid members |
| Merch / ticket sales | **GiveBacks** or **Eventbrite** (free for free events) | Link in hub; export for reporting |

### Integration Patterns

Every new integration must follow one of these three patterns — nothing else is permitted.

#### Pattern 1 — Link + Export
Embed a link in the hub (sidebar, card, or quick action). Volunteers/families use the third-party interface directly. Organizers export data (CSV, XLSX) and run a Python tool to process it.

*Examples: SignUpGenius sign-up sheet linked from Events page; GiveBacks fundraiser linked from Dashboard.*

#### Pattern 2 — API Pull (Python tool)
A Python script in `tools/` authenticates to a third-party REST API, fetches data, and either prints a terminal report or writes a file for review. The hub itself does not call external APIs — only Python tools do.

**Exception — read-only public data:** The Events page fetches from the PTA's public Google Calendar directly in the browser (`src/lib/gcal.js`). This is permitted because the calendar is public (no credentials exposed to users), the call is strictly read-only, and a Python-tool-only approach would require a manual sync step that defeats the purpose. Any future browser-side API call must meet the same bar: public endpoint, read-only, no sensitive credentials in the bundle.

*Examples: `brevo_list.py --list spring-volunteers` prints the current subscriber count; `sheets_pull.py --form rsvp-form-id` downloads RSVP responses.*

#### Pattern 3 — Webhook / Form Auto-populate
A Google Form collects responses that auto-populate a Google Sheet. A Python tool reads the Sheet via the Google Sheets API and processes the data. This is the "lightweight database" pattern for structured input (rosters, RSVPs, survey results).

*Examples: Garden Club registration form → Sheet → `roster_import.py` produces a clean CSV; Read-a-Thon kickoff RSVP form → Sheet → attendance count pulled into a dashboard update.*

### Decision Tree for New Features

```
Does this need require storing user data persistently?
│
├── No  → Add it to the Svelte hub (localStorage is fine for hub state)
│
└── Yes → Is it PII (names, emails, addresses)?
    │
    ├── Yes → Use a third-party platform (Brevo, SignUpGenius, Google Forms).
    │         Never store PII in localStorage or any file committed to git.
    │
    └── No  → Can Google Sheets handle it? (structured input, < ~1000 rows)
        │
        ├── Yes → Google Form → Sheet → Python tool (Pattern 3)
        │
        └── No  → Escalate: evaluate GiveBacks, Brevo, or Eventbrite.
                  If none fit, document the gap — do not build a database.
```

### Adding a New API Integration

1. Add credentials to `.env` (never hardcode; never commit)
2. Add the env var name and purpose to the [Environment Variables](#environment-variables) table below
3. Create `tools/your_integration.py` with a `click` CLI, using Pattern 1, 2, or 3
4. Add `pip` packages to `tools/requirements.txt`
5. Document the tool in [Using the Python Tools](#using-the-python-tools)
6. Update this table if the new platform maps to a new need

---

## What This Is

| Part | What it does |
|------|-------------|
| **Web app** (`src/`) | Svelte-based public site + board hub: project tracker, event calendar, document archive, budget dashboard, member directory, and ops guide — hosted free on Netlify |
| **Python tools** (`tools/`) | CLI scripts for generating meeting minutes, tracking fundraisers, importing rosters, and exporting reports from Quicken/GiveBacks |

---

## Design System

Brand colors are the real CHUH Tigers school colors (Cleveland Heights-University Heights City School District — [brand standards](https://www.chuh.org/departments/communications/brand-standards)), chosen for high contrast and accessibility, with navy added as a second accent because it reads as trust/education/civic rather than pure team-spirit:

| Variable | Hex | Use |
|---|---|---|
| `--brand-black` | `#14161A` | Sidebar background, primary text |
| `--brand-gold` | `#FBDE40` | Primary accent — CTAs, active nav state (always paired with black text; gold text-on-white fails contrast) |
| `--brand-gold-deep` | `#C7A600` | Gold hover/pressed state |
| `--brand-navy` | `#123C61` | Secondary "trust" accent — links, buttons, info callouts |
| `--brand-navy-lt` | `#1F5C91` | Navy hover state |

All defined in `src/styles/app.css`. Internal `/exec` data-viz badges (event/project category colors, status pills) intentionally keep their original Atlassian-style palette — they're for fast visual scanning of many rows, not brand expression, and weren't touched during the rebrand.

The shared `Sidebar.svelte` (`src/lib/components/Sidebar.svelte`) collapses to a hamburger-triggered drawer under 720px — check this after any nav change, since the public site gets real phone traffic from parents.

---

## Using the Site

### Public site (`/`) — for families

| Page | What it's for |
|------|-----------------|
| 🏠 **Home** | Mission blurb, the next upcoming event, and quick links to the 4 sections below |
| 📅 **Calendar** | Every upcoming event, filterable by category. Syncs live from the PTA Google Calendar (🗓 GCal badge). |
| 🙋 **Volunteer** | Open volunteer roles (auto-pulled from projects with no lead assigned yet), active committees, and a link to SignUpGenius |
| 💳 **Pay Dues** | Why dues matter + a payment link — **currently a placeholder**, see the TODO comment in `src/routes/public/Dues.svelte` |
| ℹ️ **About** | Mission blurb (placeholder — see [Before Real Launch](#before-real-launch)), the Executive Board officer roles (one Vice President card covers the bylaws' "up to two VPs") with current holder pulled live from `members.js`, and every active committee with a description, current lead (if any), and a "Get Involved" mailto CTA. Committee descriptions live on the `committees` objects in `stores.js`; officer descriptions are the separate `officerRoles` export — edit either there. |
| ✉️ **Contact / Help** | Executive Board names/roles + the general inbox (`ptaContact.generalEmail` in `stores.js`) — no personal emails are shown publicly |

### `/exec` — for the board

Same hub as before, just moved. The left sidebar has everything:

| Page | What to do there |
|------|-----------------|
| 🏠 **Dashboard** | Quick stats, upcoming events, budget snapshot, items needing attention |
| 📋 **Projects** | Track every committee, fundraiser, and initiative. Filter, sort, and edit in place. |
| 📅 **Events** | Annual calendar with List and Monthly views. Syncs live from the PTA Google Calendar (🗓 GCal badge); add hub-only events with "+ Add Event". |
| 📄 **Documents** | Archive of all meeting minutes, budget reports, and forms. Search, filter, open any file. |
| 💰 **Budget** | 2025-26 budget vs. actuals, category bar chart, full line-item table. |
| 👥 **Members** | Directory grouped into three fixed sections: **Executive Board**, **Committees & Volunteers**, and **Alumni**. Alumni is automatic — anyone whose service history has no current-year entry moves there. Each card shows a years-of-service timeline across all roles held. Use **⚙ Committees** to add, rename, or archive committee names. |
| 📖 **Ops Guide** | Interactive executive guide — roles, programs playbook, annual calendar, year-end checklist, Google setup, deploy instructions. Pulls live board/event data from the hub. |

**All `/exec` data is saved in your browser** (localStorage). Nothing leaves your device unless you deploy. To share across devices or hand off to the next board, use the Python tools to export/reimport source data.

---

## Using the Python Tools

### One-time setup

You'll do this once. After that, just activate the environment and run commands.

```bash
# Open Terminal and navigate to this project
cd ~/Projects/PTA

# Activate the Python virtual environment (do this every Terminal session)
source venv/bin/activate

# First time only: install dependencies
pip install -r tools/requirements.txt
```

### Tools

#### 📊 Budget Report — Summarize a Quicken export
```bash
python tools/budget_report.py --input data/budget.xlsx
python tools/budget_report.py --input data/budget.xlsx --sheet "2025-2026"
```

#### 📝 Minutes Generator — Turn notes into a formatted Word document
```bash
# Get a blank template
python tools/minutes_generator.py --template > data/minutes_draft.yaml

# Fill in data/minutes_draft.yaml in any text editor, then:
python tools/minutes_generator.py --input data/minutes_draft.yaml
# → Writes data/minutes_draft.docx
```

#### 🏃 Fundraiser Tracker — Track Read-a-Thon progress
```bash
# Basic progress vs. goal
python tools/fundraiser_tracker.py --input data/rat_donations.csv --goal 15000

# With stretch goal, GiveBacks fee, and anonymized names
python tools/fundraiser_tracker.py \
  --input data/rat_donations.csv \
  --goal 15000 \
  --stretch 18000 --stretch-label "Winter Party" \
  --platform-fee 2.75 \
  --anonymize
```
Export from GiveBacks: Login → Fundraiser → Reports → Download CSV.

#### 👥 Roster Import — Clean and validate a member list
```bash
python tools/roster_import.py --input data/members.xlsx --output data/members_clean.csv
python tools/roster_import.py --input data/members.csv  --output data/members_clean.csv --dry-run
```

---

## Using blam (No AI Needed)

`blam` is one command in the project folder that runs, checks, and builds the
site — for whoever's on the board when no AI assistant is around to ask.
It's a plain script (Terminal only, no coding required beyond typing the
command) that lives at the top of the project folder.

**One-time setup** — same as [First-Time Setup](#first-time-setup) below;
`blam` uses the same `npm install` this project already needs.

**Every time, open Terminal and:**
```bash
cd ~/Projects/PTA
./blam <command>
```

| Command | What it does | When to use it |
|---|---|---|
| `./blam dev` | Starts the site at `http://localhost:5173` and keeps running until you press Ctrl-C | Preview a change on your own computer |
| `./blam preview` | Builds the site the same way Netlify does, then serves it at `http://localhost:4173` | Double-check something *before* it goes live — closest match to the real site |
| `./blam check` | Scans the code for errors without starting anything | Quick sanity check after any edit |
| `./blam build` | Builds the production version into a `dist/` folder | Rarely needed by hand — Netlify does this automatically on `git push` |
| `./blam preflight` | Runs `check` then `build`, no server left running | The "is this safe to push?" gate. Just run `./blam` with nothing after it — same thing |
| `./blam shots` | Takes a screenshot of every page (needs `./blam dev` or `./blam preview` running in another Terminal tab first) | Confirm every page still looks right after a change |
| `./blam help` | Prints this list | Forgot a command |

If something fails, `blam` prints an error and stops — it won't leave the
site half-built. Copy the error text and either fix it yourself (developers:
see [First-Time Setup](#first-time-setup)) or hand it to an AI assistant.

**For AI assistants:** `blam` is also a keyword — see `.claude/skills/blam.md`.
Saying "blam" asks Claude to pick one item off the open-tasks backlog
([Before Real Launch](#before-real-launch) / [Possible Future Enhancements](#possible-future-enhancements)),
implement it, verify it with this same script, and update this README before
finishing.

---

## First-Time Setup (Developer)

### 1 — Homebrew (macOS package manager)

If `brew` isn't installed:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
# Apple Silicon only — add to PATH:
echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
eval "$(/opt/homebrew/bin/brew shellenv)"
```

### 2 — Node.js and Python 3.13

```bash
brew install node python@3.13
# Verify:
node --version    # v20 or v22
python3.13 --version
```

### 3 — Project dependencies

```bash
cd ~/Projects/PTA

# JavaScript (web app)
npm install

# Python (tools)
python3.13 -m venv venv
source venv/bin/activate
pip install -r tools/requirements.txt

# Environment variables (for Google Drive and email)
cp .env.example .env
# Edit .env if you're using Google integration
```

### 4 — Run locally

```bash
npm run dev        # → http://localhost:5173
```

---

## Publishing to Netlify

This repo includes `netlify.toml` (build command, publish dir, and the SPA
redirect every client-routed path needs — see [Routing Architecture](#routing-architecture)), so Netlify picks up the right settings automatically.

### Option A: Drag-and-drop (easiest, no auto-deploy)

1. Build: `npm run build` — creates a `dist/` folder
2. Go to [app.netlify.com/drop](https://app.netlify.com/drop)
3. Drag the `dist/` folder onto the page
4. You get a URL like `https://random-name.netlify.app` — rename it in Site Settings
5. To update: rebuild and drag again

### Option B: GitHub auto-deploy (recommended — this repo is set up for it)

1. This repo is `github.com/ladiletta/RoxEl-PTA` — already pushed.
2. Sign up at [netlify.com](https://netlify.com)
3. "Add new site" → "Import from Git" → connect GitHub → select `RoxEl-PTA`
4. Build settings are read from `netlify.toml` automatically (`npm run build` → `dist`)
5. If using live Google Calendar sync, add `VITE_GOOGLE_CALENDAR_ID` and `VITE_GOOGLE_CALENDAR_API_KEY` under Site Settings → Environment Variables (`.env` is gitignored, so Netlify won't have them otherwise)
6. Click Deploy. **Every `git push` to `main` auto-deploys** — both the public site and `/exec` update together, since it's one build.

**Custom domain:** Netlify → Site Settings → Domain Management → Add domain.

> **Note on data:** The `/exec` hub stores its data in your browser (localStorage). Redeploying updates the code but not the data — projects/events/members stay in whichever browser you used. The public site's Calendar/Contact/Volunteer pages read from the same `stores.js` seed data plus the live Google Calendar sync, so they show consistently for every visitor regardless of browser.

---

## Google Drive &amp; Calendar Integration

The hub syncs live with the PTA's public Google Calendar — events added there appear automatically on the Events page. The Python tools can also sync with Google Drive. Neither is required for the hub to work; everything degrades gracefully without credentials.

### Part A — Google Calendar Live Sync (Events page, ~10 min)

This is browser-based and read-only. The PTA calendar must be **public**. Any board member who can edit the PTA Google Calendar can add events — they appear in the hub on the next page load.

1. **Make the PTA calendar public**
   Google Calendar (signed in as the PTA Gmail) → Settings (gear) → Settings for my calendars → [PTA calendar name] → "Access permissions for events" → check **"Make available to public"** → OK.

2. **Find the Calendar ID**
   Same Settings page → "Integrate calendar" → copy the **Calendar ID** (looks like `abc123@group.calendar.google.com` or just the PTA Gmail address).

3. **Create a browser-safe API key** (takes ~2 min)
   - [console.cloud.google.com](https://console.cloud.google.com) → your existing "Roxboro PTA Hub" project → APIs &amp; Services → Credentials
   - "+ Create Credentials" → **API key** (this is different from the OAuth key — no user sign-in required)
   - Click "Restrict key" → API restrictions → Google Calendar API → Save
   - Optionally restrict it to your Netlify domain under "Application restrictions"

4. **Add to `.env`**
   ```
   VITE_GOOGLE_CALENDAR_ID=your-calendar-id-here
   VITE_GOOGLE_CALENDAR_API_KEY=AIza...your-api-key
   ```

5. **Deploy** — rebuild (`npm run build`) and redeploy to Netlify. Done. Events from Google Calendar now appear automatically with a 🗓 GCal badge. Edit them in Google Calendar; add PTA-hub-only events using the "+ Add Event" button.

> **Category tagging:** Google Calendar has no category field. Add a hashtag to a calendar event's description to assign a hub category: `#fundraising`, `#community`, `#enrichment`, `#teacher`, `#governance`, or `#events`. Events without a tag are filed under "Community."

### Part B — Google Drive &amp; Python Tools (~20 min, one time)

Only needed if you want to use `drive_sync.py`. Not required for the calendar sync above.

1. **Create a Google Cloud project** (skip if already done for Part A)
   [console.cloud.google.com](https://console.cloud.google.com) → New Project → "Roxboro PTA Hub" → Create.

2. **Enable APIs**
   APIs &amp; Services → Library → enable: **Google Drive API** and **Google Calendar API**

3. **Create OAuth 2.0 credentials**
   Credentials → "+ Create Credentials" → OAuth client ID → Application type: **Desktop app** → "PTA Hub CLI" → Create
   → Download JSON → save as `.google_credentials.json` in the project root

4. **Add test users**
   OAuth consent screen → Test users → add the PTA Gmail address

5. **Set environment variables**
   ```
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret
   GOOGLE_DRIVE_FOLDER_ID=folder-id-from-drive-url
   ```
   The folder ID is the long string at the end of a Drive folder URL.

6. **First run — authenticate**
   ```bash
   source venv/bin/activate
   python tools/drive_sync.py --folder docs/
   ```
   A browser window opens; sign in with the PTA Google account. The token is saved locally — you won't need to do this again.

> **Security:** Never commit `.env` or `.google_credentials.json`. Both are in `.gitignore`. Transfer them via USB, AirDrop, or encrypted means — not Slack or plain email.

---

## Project Structure

```
PTA/
├── README.md                 ← You are here
├── blam                      ← Preflight script: test/serve/build with no AI needed — see "Using blam"
├── netlify.toml              ← Build settings + SPA redirect (see Routing Architecture)
├── .env.example              ← Environment variable template
│
├── .claude/skills/run.md     ← Project skill: how to launch/build/screenshot-verify
├── .claude/skills/blam.md    ← Project skill: pick one backlog item off the README and implement it
│
├── src/
│   ├── App.svelte            ← Thin top-level router: /exec/* → ExecShell, /* → PublicShell
│   ├── ExecShell.svelte      ← Board hub shell (sidebar + nested Router basepath="/exec")
│   ├── PublicShell.svelte    ← Public site shell (sidebar + nested Router basepath="/")
│   ├── main.js               ← Entry point
│   ├── lib/
│   │   ├── stores.js         ← All data (projects, events, docs, members, committees, budget, ptaContact, officerRoles)
│   │   ├── gcal.js           ← Google Calendar live-sync (read-only, public calendar)
│   │   ├── events.js         ← Shared event helpers (merge, filter, format) — used by both sides
│   │   ├── members.js        ← Shared member helpers (grouping, avatar initials) — used by both sides
│   │   └── components/
│   │       ├── Sidebar.svelte    ← Shared left-nav shell (brand, nav items, mobile collapse)
│   │       └── EventCard.svelte  ← Shared event card (used in /exec/events and public Calendar/Home)
│   ├── routes/
│   │   ├── exec/              ← Board hub pages (unchanged behavior, just moved)
│   │   │   ├── Dashboard.svelte, Projects.svelte, Events.svelte, Documents.svelte
│   │   │   ├── Budget.svelte, Members.svelte
│   │   │   └── Guide.svelte   ← Interactive exec guide (roles, calendar, handoff, deploy)
│   │   └── public/            ← Public site pages
│   │       ├── Home.svelte, Calendar.svelte, Volunteer.svelte
│   │       ├── Dues.svelte    ← Payment link is a placeholder — see the TODO comment
│   │       ├── About.svelte   ← Mission (placeholder copy), officer roles, committees + "Get Involved"
│   │       └── Contact.svelte
│   └── styles/
│       └── app.css            ← Brand tokens (black/gold/navy) + shared component classes
│
├── static/                   ← Served as-is at the site root (Vite publicDir)
│   └── robots.txt            ← Disallows /exec (obscurity, not security — see Public Site vs. /exec)
│
├── tools/                    ← Python CLI scripts + screenshot.py (Playwright site verification)
│   ├── requirements.txt
│   ├── budget_report.py      ← Summarize budget spreadsheet by category
│   ├── roster_import.py      ← Clean and validate a member/volunteer roster
│   ├── minutes_generator.py  ← Generate meeting minutes .docx from a YAML template
│   ├── fundraiser_tracker.py ← Track Read-a-Thon (or any fundraiser) vs. goal
│   └── screenshot.py         ← Full-page screenshots of every route (public + /exec)
│
├── archive/                  ← Source documents (gitignored sensitive files)
│   ├── *.pdf                 ← Budget reports, tax certificate
│   ├── *.docx                ← Meeting minutes, letterhead
│   └── *.xlsx                ← Sign-up responses
│
├── data/                     ← Working data files (gitignored)
│   └── (Quicken exports, rosters, minutes YAML drafts go here)
│
└── venv/                     ← Python virtual environment (gitignored)
```

---

## Routing Architecture

`svelte-routing`'s nested-`Router` pattern (a `Router`'s `basepath` prop applies to all descendant `Route`/`Link` paths — see its README) is what lets one build serve two independent navigation trees:

```
App.svelte            <Router>                       (top level, no basepath)
├── Route "/exec/*"  → ExecShell.svelte    <Router basepath="/exec">
│                       ├── Route "/"         → exec/Dashboard.svelte
│                       ├── Route "/projects" → exec/Projects.svelte
│                       └── …
└── Route "/*"       → PublicShell.svelte   <Router basepath="/">
                        ├── Route "/"          → public/Home.svelte
                        ├── Route "/calendar"  → public/Calendar.svelte
                        └── …
```

The `/exec/*` route is declared **before** the public catch-all `/*` in `App.svelte` — first match wins. Because this is a client-side-only SPA (no server-side routing), `netlify.toml` redirects every path to `/index.html` so deep links like `/exec/budget` or `/calendar` resolve correctly on direct load or refresh — without it, Netlify would 404 on anything but `/`.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | [Svelte 4](https://svelte.dev/) + [Vite 5](https://vitejs.dev/) |
| Routing | [svelte-routing](https://github.com/EmilTholin/svelte-routing) — nested `Router`/`basepath` (see [Routing Architecture](#routing-architecture)) |
| Styling | CSS custom properties (no preprocessor) — brand tokens in `src/styles/app.css` |
| Data | Browser localStorage for `/exec` state; public site reads the same stores read-only (no backend required) |
| Hosting | [Netlify](https://netlify.com) (free tier), config in `netlify.toml` |
| Python | 3.13 via Homebrew; project-local `venv/` |

---

## Adding New Content

### New Python tool
1. Create `tools/your_tool.py` with a `click` entry point (`--help` works out of the box)
2. Add any new `pip` packages to `tools/requirements.txt`
3. Document it in the Tools section of this README

### New public page
1. Create `src/routes/public/YourPage.svelte`
2. Import it in `src/PublicShell.svelte`, add a `<Route path="/your-path" component={YourPage} />`, and add an entry to `navItems`
3. Add the route to `ROUTES` in `tools/screenshot.py`
4. Reuse `src/lib/events.js`/`members.js`/`stores.js` and the shared components in `src/lib/components/` before writing new logic — that's the DRY layer shared with `/exec`

### New `/exec` page
Same as above but in `src/routes/exec/` and `src/ExecShell.svelte`.

### Update budget data
Export from Quicken → save to `data/budget.xlsx` → run `python tools/budget_report.py`.
To update the in-app budget display, edit the `budgetLines` array in `src/lib/stores.js`.

---

## Environment Variables

Copy `.env.example` → `.env` (never commit `.env`).

| Variable | Purpose | Required |
|----------|---------|----------|
| `VITE_GOOGLE_CALENDAR_ID` | PTA Google Calendar ID (for live Events sync) | Calendar sync |
| `VITE_GOOGLE_CALENDAR_API_KEY` | Browser-safe API key (Calendar must be public) | Calendar sync |
| `GOOGLE_CLIENT_ID` | Google OAuth app ID | Python tools only |
| `GOOGLE_CLIENT_SECRET` | Google OAuth secret | Python tools only |
| `GOOGLE_DRIVE_FOLDER_ID` | Target Drive folder | `drive_sync.py` |
| `SMTP_HOST` / `SMTP_PORT` | Email server | Newsletter tools |
| `SMTP_USER` / `SMTP_PASS` | Email credentials | Newsletter tools |

---

## Before Real Launch

A few things were deliberately built as clearly-marked placeholders rather than guessed at:

| What | Where | To fix |
|---|---|---|
| Dues payment button is disabled | `src/routes/public/Dues.svelte` | Pick a platform (GiveBacks, Ohio PTA MemberHub, etc.), then swap in a real link |
| General contact inbox is `roxelpta@gmail.com` | `ptaContact` in `src/lib/stores.js` | Replace once the board sets up (or confirms) a real shared inbox |
| Officer personal emails aren't shown publicly | `src/routes/public/Contact.svelte` | Intentional — see [Public Site vs. /exec](#public-site-vs-exec). Change only with the board's agreement on what to expose |
| About page mission/history blurb is placeholder copy | `src/routes/public/About.svelte` | Board should review and replace with the PTA's actual mission statement/history; clearly flagged with a TODO comment and an on-page note, same pattern as the Dues placeholder |

## Possible Future Enhancements

Not built yet — noted here so the idea isn't lost, not because it's scheduled:

- **iCal feed + QR code for "add all events to your calendar."** The PTA's Google Calendar is already public, and Google publishes a free `.ics` feed for any public calendar (`https://calendar.google.com/calendar/ical/<calendar-id>/public/basic.ics`) — pointing a QR code at that URL gets one-scan calendar subscription with zero new infrastructure, consistent with the [no-database rule](#integration-policy--no-database-rule). Only worth building custom `.ics` generation if hub-only (non-GCal) events need to be included too.

- **Merge the public site and `/exec` into one logged-in experience.** Right now they're two hard-split shells (`PublicShell.svelte` / `ExecShell.svelte`, see [Routing Architecture](#routing-architecture)) with no auth anywhere — `/exec` is just unlisted (`robots.txt` + `noindex`), not access-controlled. The goal is a single nav where board members see both once "logged in." **This needs to be real auth, not just a cookie** — a client-side cookie alone provides no actual security on a static site with no backend, no stronger than the current obscurity. Two options that keep the no-backend constraint:
  - Google Sign-In (Google Identity Services), restricted to the PTA's Google Workspace domain
  - Netlify Identity (free tier)

  Per [Whose Account? The PTA's, Not an Individual's](#whose-account-the-ptas-not-an-individuals), any real auth here should be tied to the PTA's own Google account/domain, not to any one officer, so it survives board handoff.

---

## Keeping This README Current

**This README is the primary prompt reference for the project.** Every Claude session starts here. Keep it accurate.

| When this changes… | Update this README section |
|--------------------|---------------------------|
| A new Python tool is added | [Using the Python Tools](#using-the-python-tools) |
| A new Svelte route is added | [Using the Site](#using-the-site) · [Project Structure](#project-structure) |
| A new third-party service is adopted | [Integration Policy — Need → Free Tool Map](#need--free-tool-map) |
| A new `.env` variable is required | [Environment Variables](#environment-variables) |
| Deployment or hosting changes | [Publishing to Netlify](#publishing-to-netlify) |
| Architecture decisions are made | [Integration Policy](#integration-policy--no-database-rule) · [Tech Stack](#tech-stack) |
| A board position or contact changes | Update `src/lib/stores.js` (members array, serviceHistory) — not the README |
| A committee is added, renamed, or archived | Use the **⚙ Committees** panel in the Members page — persisted in localStorage (`pta_committees`). New committees get a blank `description`; add one in `stores.js` so the public About page (see [Using the Site](#using-the-site)) doesn't show an empty card |
| An officer role's duties change | Edit the `officerRoles` array in `src/lib/stores.js` — powers the About page's Executive Board section |
| A new `blam` command is added | [Using blam (No AI Needed)](#using-blam-no-ai-needed) command table, and the usage comment at the top of the `blam` script itself |
| A backlog item gets resolved (a `blam` session, or otherwise) | Update or remove its row/bullet in [Before Real Launch](#before-real-launch) or [Possible Future Enhancements](#possible-future-enhancements) — don't let a finished item linger in the backlog |

**Standing rule for Claude:** After completing any task that adds a tool, page, integration, or policy, check whether the README needs updating and do it in the same response. Do not leave the README stale.

**Length budget:** Keep this file under ~2000 lines (`wc -l README.md`). It's ~600 lines as of this update. If a change would push it over, trim first — tighten prose, drop redundant examples, or move deep one-time-setup detail into a linked file under `docs/` with a short pointer left here — rather than let it grow unbounded. Every `blam` session checks this as its last step (see `.claude/skills/blam.md`).

---

*Last updated: August 2026 · Roxboro Elementary PTA, Cleveland Heights, OH · EIN 34-6559674*
