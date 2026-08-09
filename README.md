# Roxboro Elementary PTA — Public Site + Operations Hub

> A public-facing PTA website (calendar, volunteering, dues, contact) **and** a browser-based board operations suite — one static site, two audiences, no backend.

**Three audiences, one README:**
- 📱 **Not-so-techy PTA admin?** Read [Using the Site](#using-the-site), [Using the Python Tools](#using-the-python-tools), and [Using blam (No AI Needed)](#using-blam-no-ai-needed) — that last one runs/checks the site with one command, no AI assistant required.
- 💻 **Developer / tech lead?** Start at [Tech Stack](#tech-stack) then [First-Time Setup](#first-time-setup).
- 🤖 **Claude (AI assistant)?** Read the [Integration Policy](#integration-policy--no-new-infrastructure-rule) before proposing any new feature. Keep this README current as the authoritative prompt reference for the project — update it whenever the architecture, tools, policies, or integrations change, and keep it under ~2000 lines (see [Keeping This README Current](#keeping-this-readme-current)). Routes live in `src/lib/routes.json` — one manifest, read by both shells and `tools/screenshot.py`. There's a project skill at `.claude/skills/run.md` covering how to launch/build/screenshot-verify the site. There's also `.claude/skills/blam.md` — when a message says "blam" or `/blam`, take one item from the open-tasks backlog ([Before Real Launch](#before-real-launch) / [Possible Future Enhancements](#possible-future-enhancements)) all the way to done (tested, verified, documented) per that skill's Definition of Done.

The full executive transition guide (roles, programs, annual calendar, handoff checklist) lives inside the app at **`/exec/guide`** — it pulls live data from the hub so it always reflects the current board and open projects.

---

## Public Site vs. `/exec`

This is one Vite build serving two audiences at different paths — see [Routing Architecture](#routing-architecture) for how.

| | **Public site** (`/`) | **`/exec`** (board hub) |
|---|---|---|
| Audience | Families, prospective volunteers | Board members |
| Content | Home, Calendar, Volunteer, Pay Dues, About, Contact/Help | Dashboard, Projects, Events, Documents, Budget, Members, Ops Guide |
| Data | Same `stores.js` + live Google Calendar sync, read-only presentation | Full CRUD (localStorage) |
| Access | Linked from nowhere *but* public — no auth exists anywhere in this app | **Real Google Sign-In**, verified server-side by a Netlify Function restricted to the PTA's allow-listed Google account(s) — see [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time). Falls back to the old `robots.txt` + `noindex` obscurity-only behavior (plus a visible on-page notice) until Part E's one-time setup is done, so nobody is silently locked out mid-rollout. Even signed in, don't put anything in `/exec` you wouldn't want a guessed URL to expose — see [What Actually Ships](#what-actually-ships) for why. |
| Brand | CHUH Tigers black/gold + navy accent (see [Design System](#design-system)) | Same shell/brand; internal data-viz badge colors (category/status pills) are intentionally left as the original Atlassian-style palette for scanability |

**DRY by design:** both sides pull from the same `src/lib/stores.js` (projects, events, members, committees, budget) and the same `src/lib/gcal.js` live Calendar sync — there is one source of truth, just two presentations. Shared UI lives in `src/lib/components/` (`Sidebar.svelte`, `EventCard.svelte`) and shared logic in `src/lib/events.js` / `src/lib/members.js`.

### What Actually Ships

Netlify publishes **only `dist/`** (`netlify.toml` → `publish = "dist"`), which is `index.html`, one CSS file, one JS file, and `robots.txt`. Repo tooling — `tools/`, `tools/tests/`, `src/lib/*.test.js`, `.claude/`, `screenshots/` — is **not** on the website. There are no sourcemaps. Verify any time with `blam build && find dist -type f`.

But "one build, two audiences" has a consequence worth stating plainly, because it's easy to misread the table above:

> **Everything in `src/lib/stores.js` is in the public JavaScript bundle** — board member names, any email stored there, budget lines, project notes. So is the entire `/exec` page code and its full route list. A visitor who opens developer tools can read all of it without ever visiting `/exec`.

This is inherent to a static site with no backend: the browser must receive whatever it might render. Not displaying something on the public Contact page hides it from *readers*, not from anyone who looks. Two rules follow:

- **Treat `stores.js` as public.** Anything genuinely private belongs in a third-party platform (Google Drive, Sheets), not in this repo.
- **`VITE_`-prefixed env vars are compiled into the bundle** and are public by definition. That's fine for the Calendar API key (public calendar, read-only) — but restrict that key by HTTP referrer in Google Cloud Console so it can't be lifted and spent against the PTA's quota. Never put a write-scoped or billable secret behind a `VITE_` name; that's what [Pattern 4](#pattern-4--netlify-function-the-escape-hatch) is for.

Real access control requires server-side verification — that's what gates `/exec` itself now ([Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)), but it doesn't change the paragraph above: everything in the bundle, `/exec`'s included, still ships to every visitor.

---

## Integration Policy — No New Infrastructure Rule

> **For Claude and future developers:** Read this section before proposing any new feature. It is a binding architectural constraint, not a preference.

### The Principle

This hub has **no database and no infrastructure of its own.** That is a permanent constraint, not a temporary limitation. All persistent state lives in browser `localStorage`, third-party SaaS platforms, or flat files on disk.

The test for any proposal is not "does this run code somewhere?" — it's:

> **Would this add something a future board has to provision, maintain, pay for, or remember the password to?**

If yes, it's out. Volunteer boards turn over every year or two; anything that needs tending will stop being tended. That's the actual risk this rule exists to prevent, and it's why the rule is about *ongoing burden*, not about compute.

When a workflow need arises (sign-ups, mailings, surveys, payments, scheduling), the answer is:
1. **Find the free SaaS tool** that already solves it
2. **Connect to it via API** using a Python tool, or embed/link it in the hub
3. **Never build what a free platform already does**

### What Netlify Already Gives Us (And Why It's In Bounds)

Deploying this site *requires* a Netlify account — it's in the setup instructions, it's free, and every PTA replicating this repo will have one. So Netlify's own free primitives are **not new infrastructure**: no new vendor, no new signup, no new bill, nothing extra to hand to next year's treasurer. Using them is the same instinct as the rest of this policy, applied to a dependency we already have.

That makes a narrow, deliberate set of things available that a pure static site can't do:

| Netlify primitive | What it unlocks here | Status |
|---|---|---|
| **Netlify Functions** | A place to keep a secret. An API key that must never ship in a browser bundle (Brevo, any write-scoped Google call) can live in a function's env vars instead — which is what currently forces email to be Python-tool-only | Not built — see [Possible Future Enhancements](#possible-future-enhancements) |
| **Netlify Functions + Identity** | **Real** auth for `/exec`. A function verifies a Google ID token server-side; a browser cookie alone can't | ✅ In use — `netlify/functions/verify-exec-access/verify-exec-access.js`, see [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) |
| **Netlify Forms** | A working contact form on a static page, with no backend — and, crucially, with **no email address in the bundle to scrape** | ✅ In use — `src/lib/components/ContactForm.svelte`. See [Protecting Emails and Privacy](#protecting-emails-and-privacy) |

**The line, and it is a hard one:** a function may act as a **credential broker or verifier** — it holds a secret, checks a token, proxies a call. It may **never be a datastore**. In particular **Netlify Blobs is out of bounds**: it is a database wearing a different hat, and adopting it would quietly reintroduce exactly the state-you-must-maintain problem this whole policy exists to avoid. Data belongs in the SaaS platform that owns it.

Two practical notes: functions are stateless, so anything one writes must go to a third-party platform, not to disk. And Netlify does not publish free-tier function quotas on its pricing or docs pages (they're behind a billing FAQ) — confirm current limits before relying on volume, though a single elementary school's traffic is nowhere near any plausible ceiling.

### Whose Account? The PTA's, Not an Individual's

**Standing order:** wherever a free API/SaaS integration is possible, use the **PTA's own Gmail/Google Workspace account** — never a board member's personal account — for credentials, OAuth consent, and data ownership (calendars, Drive folders, Sheets, Forms).

This makes the hub portable across board turnover (next year's board can't manage what they don't own) and replicable for other PTAs/organizations who want to reuse this pattern. It's the same free-SaaS-over-custom-infra instinct as the no-new-infrastructure rule above, applied one level deeper: free SaaS *under the org's own identity*, not an individual's.

- Google Calendar sync, Drive integration, and any future Sheets/Forms integration → PTA account, not personal
- Setup instructions in this README are written as "signed in as the PTA Gmail" for this reason — keep new instructions consistent
- `/exec`'s sign-in gate ([Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)) follows the same rule: `EXEC_ALLOWED_GOOGLE_DOMAIN`/`EXEC_ALLOWED_GOOGLE_EMAILS` name the PTA's own account(s), not any one officer's, so the allow-list survives board handoff without editing code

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

**Implemented by `tools/sheets_pull.py`** — pulls any Sheet (or Form-responses tab) down to CSV, which then chains into `roster_import.py` or `fundraiser_tracker.py`.

*Examples: Garden Club registration form → Sheet → `sheets_pull.py` → `roster_import.py` produces a clean CSV; Read-a-Thon kickoff RSVP form → Sheet → attendance count pulled into a dashboard update.*

**Read/write variant — `tools/vendor_contacts.py`:** the same "Sheet as lightweight database" idea, but the board edits records through the tool (or by hand in the Sheet) instead of a Form populating it one-way. This is the one deliberate exception to every other tool here being read-only — see [Part D](#part-d--vendor-contacts-write-access-5-min-one-time). Reach for this shape only when the data genuinely needs editing after the fact, not for anything Pattern 1's link-and-export already covers.

#### Pattern 4 — Netlify Function (the escape hatch)
When something genuinely cannot work client-side — a secret that must not ship in the bundle, or a token that must be verified rather than trusted — a small Netlify Function may broker it. Its first (and so far only) use is `netlify/functions/verify-exec-access/verify-exec-access.js` ([Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)) — stateless, one job, no data storage, per the rules above.

Rules: stateless only, one narrow job per function, secrets in Netlify env vars (never in the repo), and **no data storage** (see the hard line in [What Netlify Already Gives Us](#what-netlify-already-gives-us-and-why-its-in-bounds)). Prefer Patterns 1–3 whenever they can do the job.

*In use: verifying a Google sign-in for `/exec` ([Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)). Candidate for later: proxying a Brevo send so the API key stays server-side.*

### Decision Tree for New Features

```
Does this need require storing user data persistently?
│
├── No  → Does it need a secret, or to verify who someone is?
│   │
│   ├── No  → Add it to the Svelte hub (localStorage is fine for hub state)
│   │
│   └── Yes → Can a Python tool do it on someone's laptop instead? (Pattern 2)
│       │
│       ├── Yes → Do that. It's simpler and there's nothing to deploy.
│       │
│       └── No  → Netlify Function as a broker/verifier only (Pattern 4).
│                 Stateless. Never a datastore.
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
                  (Netlify Blobs is NOT the answer here. It's a database.)
```

### Adding a New API Integration

This checklist is for Patterns 1–3 (a Python tool). For a Pattern 4 Netlify Function instead, `netlify/functions/verify-exec-access/verify-exec-access.js` and [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) are the template to follow — same spirit (env vars documented, credentials never committed), different mechanics (Node, deployed with the site, registered in `netlify.toml`'s `[functions]` block instead of `tools/pta.py`).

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
| 📅 **Calendar** | Every upcoming event, filterable by category. Syncs live from the PTA Google Calendar (🗓 GCal badge). Ends with a **Never miss an event** card — Apple/Outlook, Google Calendar, and copy-the-feed buttons that subscribe a family to the live calendar (`src/lib/subscribe.js`). Hides itself entirely if no calendar is configured. Printable version: [Calendar QR](#-calendar-qr--printable-subscribe-code). |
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
| 📄 **Documents** | Archive of all meeting minutes, budget reports, and forms. Search, filter, open any file. Syncs live from a public Google Drive folder (📁 Drive badge) alongside hand-entered ones — see [Part B](#part-b--google-drive-public-folder-browser-side-10-min-one-time). A file already pasted in by hand isn't duplicated when it also shows up via sync. |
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

### One command for all of them

You don't have to remember six filenames. `blam tools` prints the menu and runs any of them:

```bash
blam tools                                   # what's available
blam tools pdf --input data/budget.pdf       # run one
blam tools pdf --help                        # full options for that tool
```

Each tool also still works as a plain script (`python tools/pdf_extract.py …`) if you prefer.

### Tools

#### 📄 PDF Extract — Turn a PDF into something readable
PTA life arrives as PDFs: district letters, bank statements, budget reports, the bylaws. This pulls the text and tables out so you can search them, paste them somewhere useful, or hand them to an AI assistant — which can't open a binary file.

```bash
# Whole document to Markdown, printed to the screen
blam tools pdf --input data/budget_2026.pdf

# Save it, and write every detected table as its own CSV (opens in Excel)
blam tools pdf --input data/budget_2026.pdf --out data/budget_2026.md --tables

# Just some pages
blam tools pdf --input data/bylaws.pdf --pages 3-7
```

Ruled tables extract well; columns separated only by spacing often don't. Scanned pages have no text to extract at all — the tool says so rather than silently producing nothing.

#### 📥 Sheets Pull — Download a Google Sheet as CSV
The missing half of [Pattern 3](#pattern-3--webhook--form-auto-populate): a Google Form collects RSVPs or sign-ups into a Sheet, and this pulls that Sheet down so another tool can process it.

```bash
# The sheet id is the long string in its URL:
# docs.google.com/spreadsheets/d/<THIS PART>/edit
blam tools sheets --sheet-id 1AbC…xyz --out data/rsvps.csv
blam tools sheets --sheet-id 1AbC…xyz --list-tabs

# Then chain it:
blam tools roster -i data/rsvps.csv -o data/roster_clean.csv
```

Requires `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` (see [Environment Variables](#environment-variables)) and a one-time browser sign-in — **as the PTA's Google account**, not your own. The token caches in `data/` so you only consent once per computer.

#### 🗂 Vendor Contacts — a Sheet as a bootstrap vendor directory
The one tool here with **write** access — everything else in `tools/` only reports on PTA data (see [Part D](#part-d--vendor-contacts-write-access-5-min-one-time) for why that's the exception, not the norm). Stores caterers, printers, photographers, DJs — whoever the board hires for events — in a Sheet, so the info survives board handoff instead of living in someone's old email.

```bash
blam tools vendors list
blam tools vendors list --category catering
blam tools vendors list --all                     # include inactive

blam tools vendors add --name "Rosie's Bakery" --category catering \
    --contact "Rosie Alvarez" --email rosie@example.com --phone 555-0100

blam tools vendors update 3 --phone 555-0199       # row number from `list`
blam tools vendors deactivate 3                    # soft-delete — keeps the history
```

Requires `VENDOR_SHEET_ID` (see [Part D](#part-d--vendor-contacts-write-access-5-min-one-time)). An empty sheet gets its header row written automatically on first use.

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

#### 🔗 Calendar QR — printable subscribe code
```bash
# The default: a quarter-page PDF card with the tiger in the middle
blam tools qr

# Vector, for a designer or a bigger poster
blam tools qr --format svg --out data/flyer.svg

# Plain code, no mascot · or point it at something else entirely
blam tools qr --no-logo
blam tools qr --url https://roxel-pta.netlify.app
```

Encodes the same public Google Calendar feed the Calendar page's **Never miss an event** buttons hand out, so a family that scans it from a backpack flyer gets a live subscription — events the board adds later appear on their own, with nothing to re-print. Needs `VITE_GOOGLE_CALENDAR_ID` (see [Environment Variables](#environment-variables)); writes to `data/` by default, which is gitignored.

The tiger sits on top of the code, which works because a QR code carries enough redundancy to lose part of itself and still read. `LOGO_FRACTION` and `LEVEL_WITH_LOGO` in `tools/qr_poster.py` share that budget — the mascot covers ~7% of a code rated to lose 30% — and a test fails if they drift apart. **Scan any code yourself before it goes home in three hundred backpacks:** a wrong URL still produces a perfectly valid-looking QR, and nothing on the card reveals the mistake.

No new dependency — reportlab was already here for PDF generation and ships a QR widget. PNG output is deliberately not offered, because reportlab's raster backend would need `rlPyCairo` added; PDF prints and SVG scales.

#### 🖼 Social Image — the card people see when the site is texted
```bash
blam tools og                      # rewrites static/og-image.png
blam tools og --out /tmp/card.png  # somewhere else, to preview first
```

A link with no `og:image` previews in iMessage as a bare grey bubble with one line of text; with one, it becomes a full-width card. That difference is most of whether a parent taps a link another parent forwarded, so the image is part of the site rather than decoration.

**The output is committed** to `static/og-image.png` and served as a plain static asset — it is *not* generated during the Netlify build, because a deploy shouldn't depend on Python. Regenerate it only when branding changes, then commit the result. Apple and Facebook cache previews hard: a changed image can take days to appear in a thread that already showed the old one.

The tags live in `index.html`. Two rules they have to keep, both enforced by tests in `tools/tests/test_og_image.py`:

- **`og:image` must be an absolute `https://` URL.** Apple and Facebook fetch it from their own servers, where a relative path resolves to nothing. This is the most common reason a preview is silently blank.
- **The declared `og:image:width`/`height` must match the real file.** They're hardcoded as 1200×630.

**Known limitation:** this is a single-page app and `netlify.toml` rewrites every path to `index.html`, so the tags describe the *site*, not the current route — a texted `/calendar` link previews with the same card as the home page. See [Possible Future Enhancements](#possible-future-enhancements).

#### 🐯 About the tiger

The site draws the mascot as the 🐯 emoji, which doesn't travel — reportlab has no colour-emoji font, so a PDF renders it as a hollow box. Rather than embed the district's own tiger, whose licensing we don't own, `tools/lib/mascot.py` holds the PTA's own, drawn as plain coordinates in one unit-sized space.

It lives there, and not in either tool, because **two tools draw it with two different libraries** — the QR card in reportlab (vector, y-up) and the social image in Pillow (raster, y-down). Written twice it would drift and the two tigers would stop matching. Each tool holds a thin adapter over the shared geometry.

---

## Using blam (No AI Needed)

`blam` is one command that runs, checks, tests, builds, and photographs the
site — for whoever's on the board when no AI assistant is around to ask. It's
a plain script (Terminal only, no coding required beyond typing the command)
that lives at the top of the project folder.

**One-time setup** — same as [First-Time Setup](#first-time-setup) below,
plus:

```bash
cd ~/Projects/PTA
./blam install
```

That makes plain `blam` work from any folder. `./blam` from inside the project
folder always works too — that's what you type before installing, and it never
stops working.

| Command | What it does | When to use it |
|---|---|---|
| `blam dev` | Starts the site at `http://localhost:5173` and keeps running until you press Ctrl-C | Preview a change on your own computer |
| `blam preview` | Builds the site the same way Netlify does, then serves it at `http://localhost:4173` | Double-check something *before* it goes live — closest match to the real site |
| `blam check` | Scans the code for errors without starting anything | Quick sanity check after any edit |
| `blam test` | Runs the automated tests — Vitest for the site, pytest for the tools | After changing any logic. See [Testing](#testing) |
| `blam build` | Builds the production version into a `dist/` folder | Rarely needed by hand — Netlify does this on `git push` |
| `blam shots` | Screenshots every page. Starts and stops its own server, so you don't need a second Terminal | Confirm every page still looks right after a change |
| `blam tools` | The Python tools menu — PDFs, rosters, fundraisers, Sheets | See [Using the Python Tools](#using-the-python-tools) |
| `blam privacy` | Checks the built site for emails/phones that shouldn't be public | Automatic in `preflight`; run alone after touching `stores.js` |
| `blam alternatives` | Asks whether our free-tier stack is still the right one | Every ~6 months — it tells you when. See [Appendix: Technical Alternatives](#appendix-technical-alternatives-vendor-watch) |
| `blam preflight` | `check` + `test` + `build` + `privacy`, no server left running | The "is this safe to push?" gate. Running `blam` with nothing after it does the same |
| `blam install` | Puts `blam` on your PATH so it works from any folder | Once, at setup |
| `blam uninstall` | Undoes that | If you move or delete the project |
| `blam help` | Prints this list | Forgot a command |

### You can also just say what you mean

`blam` accepts plain phrasing and tells you which command it picked, so you
learn the short form by using it:

```
$ blam is this safe to push
→ preflight
🧪 blam preflight — check + test + build …

$ blam take screenshots
→ shots
📸 Screenshotting every page …
```

`run the tests`, `any errors?`, `start the site`, `show me the real site`,
`what tools do you have`, `ship it` — all understood. A typo gets a
suggestion (`blam scrensht` → *Did you mean: blam shots*) rather than a wall
of usage text.

### If `blam` runs the wrong thing

Some machines define a `blam` shell function in `~/.zshrc` that finds each
project through its `tools/dev.sh` — handy if you use the same word in more
than one repo. This project ships a `tools/dev.sh` that hands off to this
script, so that setup works here automatically, and `blam install` detects it
and skips the symlink rather than fighting it.

`blam install` also warns if anything *else* on your machine is shadowing the
command, and tells you where it's defined. If `blam` ever does something
unexpected, run `./blam install` again — it'll say what's actually winning.

If something fails, `blam` prints an error and stops — it won't leave the
site half-built. Copy the error text and either fix it yourself (developers:
see [First-Time Setup](#first-time-setup)) or hand it to an AI assistant.

**For AI assistants:** `blam` is also a keyword — see `.claude/skills/blam.md`.
Saying "blam" asks Claude to take one item from the open-tasks backlog
([Before Real Launch](#before-real-launch) / [Possible Future Enhancements](#possible-future-enhancements))
all the way to done — implemented, tested, verified with this same script, and
documented here before finishing.

---

## Testing

`blam test` runs both suites; `blam preflight` runs them plus a build, and is
the gate before pushing.

| Suite | Covers | Lives in |
|---|---|---|
| **Vitest** | Pure logic in `src/lib/` — event merging and date math, member grouping, Google Calendar mapping, calendar subscribe URLs, Drive file mapping/merging, route-manifest integrity, `/exec` sign-in (`execAuth.js`) — plus the `verify-exec-access` Netlify Function's allow/deny logic and HTTP handler, with `OAuth2Client` mocked | `src/lib/*.test.js`, `netlify/**/*.test.js` |
| **pytest** | The shared tool layer (`tools/lib/`), PDF extraction, the privacy audit, the QR card, the mascot geometry and social image, the vendor-watch scheduler, and the `blam` natural-language command resolver | `tools/tests/` |

Currently 144 Vitest + 179 pytest tests, running in about 14 seconds together.

**What's worth testing here.** These are the places where being wrong is quiet
rather than loud — a Google all-day event that renders as a two-day range, a
past officer who never drops off the public list, a QR code that encodes a
subtly wrong URL and still prints perfectly, a Drive file that duplicates one
already pasted in by hand, a new page that's navigable but never
screenshotted. Component rendering is deliberately *not* covered yet; `blam
shots` is the visual check, and since 2026-08-09 it also diffs each run
against a saved baseline — see [Screenshots as the visual check](#screenshots-as-the-visual-check).

**`blam shots` itself had a silent failure mode, found and fixed 2026-08-09:**
its server-readiness check only ever tried IPv4 `127.0.0.1`, and Vite's
preview server binds IPv6-only `::1` on some machines — so it reported
"Preview server never came up" for a server that was, in fact, up and serving.
`port_is_open()` in `tools/screenshot.py` now resolves and tries every address
`localhost` maps to, and `tools/tests/test_screenshot.py` pins an IPv6-only
listener as the regression case.

**Testing a Netlify Function is two layers, not one.** `netlify/functions/verify-exec-access/verify-exec-access.test.js` covers the logic (`isAuthorized`, every status code) with `google-auth-library` mocked — that's what `npm run test`/`blam test` runs, same as everything else. It does *not* prove the real esbuild bundle actually boots on Netlify's runtime. For that, `npm run dev:functions` (`netlify dev`) serves the real, unmocked function, and a `curl -X POST http://localhost:8888/.netlify/functions/verify-exec-access -d '{"credential":"x"}'` against it is the check that the dependency actually loads — worth re-running after any change to that function or its dependencies, not just after touching the test file.

```bash
blam test                       # everything
npm run test                    # just the site suite
npm run test -- --watch         # re-run on save while developing
venv/bin/python -m pytest tools/tests -q    # just the tools suite
```

### Screenshots as the visual check

```bash
blam shots                      # desktop, every page
blam shots --viewport both      # desktop + mobile — checks the collapsed sidebar
blam shots --page calendar      # one page
blam shots --update-baseline    # accept this run as the new baseline
blam shots --no-diff            # skip the baseline comparison
open screenshots/index.html     # contact sheet: every page, one browser tab
```

It builds the site, starts a preview server, shoots all 13 routes in parallel,
and shuts the server down — about 14 seconds for both viewports. If a server
is already running on `:4173` it uses that instead of starting its own.

Check mobile after any nav or layout change: the public site gets real phone
traffic from parents, and the sidebar becomes a drawer under 720px.

**Baseline diffing.** If `screenshots/baseline/<viewport>/` holds a prior run
(created with `--update-baseline`), every subsequent `blam shots` compares
each new screenshot against it — pixel deltas below a small noise floor
(anti-aliasing/PNG-reencode jitter) don't count, and the aggregate percentage
still has to clear `--diff-threshold` (default 0.1%) before a page is called
"changed". Changed pages get a diff image at `screenshots/diff/<viewport>/`
and a badge + link on the contact sheet; unchanged pages just get a quiet
"unchanged" badge. `screenshots/` is entirely gitignored, so a baseline is
local to your machine, not a committed golden set — and this is a *review
aid*, not a gate: it never changes `blam shots`' exit code, and `blam
preflight` doesn't run `shots` at all. Pixel diffing is too sensitive to
font rendering across machines to safely hard-fail a build on; the point is
to make "look at the contact sheet" fast, not to automate it away.

One known, harmless source of diff noise: `exec-dashboard`'s time-of-day
greeting (`new Date().getHours()`) changes the page's text depending on when
you run `blam shots`, so it can show up as "changed" with zero code change.
`blam shots` prints a note when that happens.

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

Plain `npm run dev` (Vite only) has no server to answer `/exec`'s sign-in check — use `npm run dev:functions` instead (runs `netlify dev`, installed as a dev dependency) whenever you're touching `execAuth.js`, `ExecSignIn.svelte`, or the Netlify Function itself; see [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time).

---

## Publishing to Netlify

This repo includes `netlify.toml` (build command, publish dir, and the SPA
redirect every client-routed path needs — see [Routing Architecture](#routing-architecture)), so Netlify picks up the right settings automatically.

### Option A: Drag-and-drop (easiest, no auto-deploy)

1. Build: `npm run build` — creates a `dist/` folder
2. Go to [app.netlify.com/drop](https://app.netlify.com/drop)
3. Drag the `dist/` folder onto the page
4. You get a URL like `https://random-name.netlify.app` — rename it in Project configuration → General → Site details
5. To update: rebuild and drag again

> **This option does not deploy the Netlify Function** — dragging `dist/` only ships what Vite built, and `netlify/functions/` lives outside it. `/exec` will show the "sign-in isn't set up" fallback (see [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)) on a drag-and-drop deploy no matter how `.env` is set. Use Option B for real sign-in.

### Option B: GitHub auto-deploy (recommended — this repo is set up for it)

1. This repo is `github.com/ladiletta/RoxEl-PTA` — already pushed.
2. Sign up at [netlify.com](https://netlify.com)
3. "Add new site" → "Import from Git" → connect GitHub → select `RoxEl-PTA`
4. Build settings are read from `netlify.toml` automatically (`npm run build` → `dist`)
5. Add every `.env` variable from [Environment Variables](#environment-variables) marked "Also set in Netlify" under **Project configuration → Environment variables** — `.env` is gitignored, so Netlify won't have them otherwise, and a missing one fails silently rather than breaking the build
6. Click Deploy. **Every `git push` to `main` auto-deploys** — both the public site and `/exec` update together, since it's one build.

**Custom domain:** Netlify → Project configuration → Domain management → Add a domain.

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
   - [console.cloud.google.com/apis/credentials](https://console.cloud.google.com/apis/credentials) → your existing "Roxboro PTA Hub" project
   - "+ Create Credentials" → **API key** (this is different from the OAuth client below — no user sign-in required)
   - Click "Restrict key" → API restrictions → Google Calendar API → Save
   - **Restrict "Application restrictions" → Websites → your Netlify domain.** Not optional: an unrestricted key can be lifted straight out of the published bundle and spent against the PTA's quota. Verified live on 2026-08-09 — the deployed key was unrestricted and worked from any origin with no referrer sent at all.

4. **Add to `.env`**
   ```
   VITE_GOOGLE_CALENDAR_ID=your-calendar-id-here
   VITE_GOOGLE_CALENDAR_API_KEY=AIza...your-api-key
   ```

5. **Deploy** — rebuild (`npm run build`) and redeploy to Netlify. Done. Events from Google Calendar now appear automatically with a 🗓 GCal badge. Edit them in Google Calendar; add PTA-hub-only events using the "+ Add Event" button.

> **Category tagging:** Google Calendar has no category field. Add a hashtag to a calendar event's description to assign a hub category: `#fundraising`, `#community`, `#enrichment`, `#teacher`, `#governance`, or `#events`. Events without a tag are filed under "Community."

### Part B — Google Drive public folder, browser-side (~10 min, one time)

Powers the 📁 Drive-synced files on the `/exec` Documents page (`src/lib/driveFiles.js`) and, eventually, a public-facing view of the same folder. Same no-OAuth pattern as Part A: a restricted API key reading a folder that's been explicitly shared with the world — nobody signs in, ever.

1. **Enable the Drive API** (skip if already on) — [console.cloud.google.com/apis/library/drive.googleapis.com](https://console.cloud.google.com/apis/library/drive.googleapis.com) → Enable

2. **Share a *dedicated* public folder** — not an existing working folder. In the PTA's Drive: right-click a folder made for this → Share → General access → **Anyone with the link → Viewer**. Only ever put files there the board has deliberately decided are public — see [Protecting Emails and Privacy](#protecting-emails-and-privacy).

3. **Copy its ID** — open the folder, take the string after `/folders/` in the URL.

4. **Create and restrict the key** — Credentials → + Create Credentials → API key (a separate key from Part A's, so their restrictions stay independent):
   - API restrictions → **Google Drive API** only
   - Application restrictions → Websites → your Netlify domain, **and for local testing:** `http://localhost:5173/*` (dev server) and `http://localhost:4173/*` (`blam shots` / preview) — easy to forget, and the failure is a silent "Requests from referer … are blocked" that only shows up in the browser console.

5. **Add to `.env`, and in Netlify too:**
   ```
   VITE_GOOGLE_DRIVE_API_KEY=your-key-here
   VITE_GOOGLE_DRIVE_PUBLIC_FOLDER_ID=your-folder-id-here
   ```
   **Both vars need the `VITE_` prefix** — Vite only exposes `VITE_`-prefixed vars to browser code (`import.meta.env`). Without it, the feature fails with no error at all: no console warning, no build failure, just a page that never shows the synced files. This bit this exact project on 2026-08-09.

### Part C — Google Drive &amp; Sheets, Python tools (~15 min, one time)

Only needed for tools that read the PTA's *private* Drive/Sheets as a signed-in user — today that's [Sheets Pull](#-sheets-pull--download-a-google-sheet-as-csv). Not required for Parts A or B above, which use plain API keys and no sign-in.

> **Application type must be "Desktop app."** `tools/lib/google.py` uses `InstalledAppFlow`, which authenticates through a loopback redirect and builds the flow directly from `GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET` — there is no downloaded credentials file to save anywhere. A **Web application** client is the wrong type here — it's the one that asks for *Authorized JavaScript origins* and *redirect URIs*, neither of which this flow has any use for. If Google is asking you for a JavaScript origin, back up and change the application type.

1. **Enable APIs** (skip any already on) — [Drive API](https://console.cloud.google.com/apis/library/drive.googleapis.com) and [Sheets API](https://console.cloud.google.com/apis/library/sheets.googleapis.com)

2. **Create the OAuth client** — [console.cloud.google.com/auth/clients](https://console.cloud.google.com/auth/clients) → Create Client → Application type: **Desktop app** → name it "PTA Hub CLI" → Create. Copy the **Client ID** and **Client secret** from the dialog — that's it, no file to download.

   *(Google restructured this screen in 2024 — the old "OAuth consent screen" menu item is gone. It's now **Google Auth Platform**, split into Branding / Audience / Clients tabs. If your console still shows the old single-page layout, these steps still apply, just under the older label.)*

3. **Add test users** — [console.cloud.google.com/auth/audience](https://console.cloud.google.com/auth/audience) → Test users → Add → the PTA Gmail address. While the app is in "Testing" mode, only listed accounts can complete sign-in, and Google's error for this doesn't say so — it just looks broken.

4. **Set environment variables** (local machine only — do **not** add these to Netlify; the site build has no use for them):
   ```
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=your-client-secret
   ```

5. **First run — authenticate:**
   ```bash
   source venv/bin/activate
   blam tools sheets --sheet-id <a sheet id from the PTA Drive> --out data/test.csv
   ```
   A browser window opens; sign in with the **PTA** Google account. The token caches to `data/.google-token.json` (gitignored), so consent happens once per machine. Scopes are read-only Drive + Sheets — see `DEFAULT_SCOPES` in `tools/lib/google.py`.

> **Security:** Never commit `.env`. It's in `.gitignore`. Transfer credentials via USB, AirDrop, or encrypted means — not Slack or plain email.

### Part D — Vendor contacts, write access (~5 min, one time)

Only needed for [Vendor Contacts](#-vendor-contacts--a-sheet-as-a-bootstrap-vendor-directory), the one tool that writes back to a Sheet instead of just reading one. If Part C above is already done (`GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET` set, one sign-in completed), you don't need to touch the Google Cloud Console again — the OAuth client, Branding, and test user from Part C are reused as-is.

1. **Create (or pick) a Sheet** in the PTA's Drive for vendor contacts — a blank one is fine; the tool writes its own header row (Name, Category, Contact Name, Email, Phone, Website, Notes, Status, Last Updated) the first time it runs against an empty sheet.

2. **Set the environment variable:**
   ```
   VENDOR_SHEET_ID=the-id-from-the-sheet-url
   ```

3. **First run — one extra consent:** `tools/lib/google.py` caches one token per machine, scoped to whatever the broadest tool run so far has needed. Since Part C only ever asked for read-only access, the first `blam tools vendors …` run will pop the browser again to upgrade that token to read/write (`SPREADSHEET_WRITE_SCOPES`) — sign in as the PTA account again, same as before. Every tool after that, read-only or not, reuses the upgraded token.

   ```bash
   blam tools vendors list
   ```

> **Why write access is the exception, not the norm:** every other Google-backed tool here is deliberately read-only (`DEFAULT_SCOPES` in `tools/lib/google.py`) — these tools report on PTA data, they don't rewrite it. Vendor Contacts is the one place that principle is relaxed, because the whole point is a small store the board can edit. If you're building a new tool and reaching for `SPREADSHEET_WRITE_SCOPES`, ask first whether it actually needs to write, or whether `sheets_pull.py` already covers it.

### Part E — Google Sign-In for `/exec`, browser + Netlify Function (~20 min, one time)

The real access-control unlock for `/exec` (see [Public Site vs. `/exec`](#public-site-vs-exec)): a Google Sign-In button in the browser, verified server-side by the repo's one Netlify Function (`netlify/functions/verify-exec-access/verify-exec-access.js`, [Pattern 4](#pattern-4--netlify-function-the-escape-hatch)) — replacing the old `robots.txt`/`noindex`-only gate, which was explicitly documented as obscurity, not security. **This is a separate, second OAuth client from Part C's** — that one is a Desktop app client for Python tools; this one must be a **Web application** client, or Google Identity Services won't run in the browser.

1. **Create the client:** [console.cloud.google.com/auth/clients](https://console.cloud.google.com/auth/clients) → Create Client → Application type: **Web application**. The Branding/Audience setup from Part C lives at the project level and is shared across clients — you don't need to redo it.
2. **Authorized JavaScript origins** → add your Netlify domain, plus for local testing: `http://localhost:5173` (`npm run dev`) and `http://localhost:8888` (`npm run dev:functions`, i.e. `netlify dev` — the only way to exercise the Function locally; plain `npm run dev` has no server to answer the Function's route, so sign-in will silently fail under it). **No redirect URI is needed** — unlike Part C, Google Identity Services never redirects.
3. **Copy the Client ID.** A Web application client used this way has no secret to copy — GIS never sends one, and there's nothing to keep private about a client ID (it's meant to be public, unlike an API key).
4. **Decide domain vs. allow-list** for who's let in: `EXEC_ALLOWED_GOOGLE_DOMAIN` checks the token's Workspace `hd` claim (the clean answer if the PTA is ever on Google Workspace); `EXEC_ALLOWED_GOOGLE_EMAILS` is a comma-separated fallback for a plain Gmail account. At least one is required. The PTA's own inbox is a plain Gmail address today ([Protecting Emails and Privacy](#protecting-emails-and-privacy)), so the email allow-list is what actually applies right now.
5. **Add to `.env`, and in Netlify too** (the Function-only vars need Netlify specifically because the deployed Function reads them at runtime — a local-only `.env` doesn't reach it):
   ```
   VITE_GOOGLE_CLIENT_ID=your-web-client-id.apps.googleusercontent.com
   EXEC_ALLOWED_GOOGLE_DOMAIN=
   EXEC_ALLOWED_GOOGLE_EMAILS=board-member@gmail.com,another@gmail.com
   ```
6. **Try it locally:** `npm run dev:functions` (installs/runs `netlify dev`, which serves both the site and the Function together on `:8888`), then open `/exec` and sign in.

> **Until this is done, `/exec` behaves exactly as it always has** — full access, `noindex` only — plus a visible on-page notice that real sign-in isn't set up yet. It's a rollout safeguard, not a bug: nobody using this repo before Part E is complete gets silently locked out, and nobody is misled into thinking the obscurity-only state is actually secure.

> **What this does and doesn't secure:** a verified sign-in proves whoever's looking at `/exec` holds valid credentials for an allow-listed Google account — that's real, and a cookie alone could never do it. It does **not** hide `/exec`'s code or data from someone who opens dev tools: the entire bundle ships to every visitor regardless of route (see [What Actually Ships](#what-actually-ships)), because there's no server to withhold it from them. That ceiling predates this feature; Part E moves who can *reach the UI*, not what the UI itself contains.

---

## Project Structure

```
PTA/
├── README.md                 ← You are here
├── blam                      ← Preflight script: test/serve/build with no AI needed — see "Using blam"
├── netlify.toml              ← Build settings, [functions] dir, + SPA redirect (see Routing Architecture)
├── .env.example              ← Environment variable template
├── .nvmrc                    ← Node version, read by Netlify for both the build and Functions
├── .netlifyignore            ← Keeps a Function's *.test.js sibling from being deployed as its own function
│
├── .claude/skills/run.md     ← Project skill: how to launch/build/screenshot-verify
├── .claude/skills/blam.md    ← Project skill: take one backlog item all the way to done
│
├── netlify/functions/
│   └── verify-exec-access/   ← The one Netlify Function — verifies a Google Sign-In ID token for /exec (Part E)
│       ├── verify-exec-access.js       ← handler + isAuthorized()
│       └── verify-exec-access.test.js  ← sibling test, not a second function — see .netlifyignore
│
├── src/
│   ├── App.svelte            ← Thin top-level router: /exec/* → ExecShell, /* → PublicShell
│   ├── ExecShell.svelte      ← Board hub shell — real sign-in gate (execAuth.js) + sidebar + nested Router basepath="/exec"
│   ├── PublicShell.svelte    ← Public site shell (sidebar + nested Router basepath="/")
│   ├── main.js               ← Entry point
│   ├── lib/
│   │   ├── routes.json       ← THE route manifest — both shells and screenshot.py read it
│   │   ├── contact.js        ← Contact-form topics/validation — deliberately holds NO address
│   │   ├── routes.js         ← Thin accessor over routes.json (routesFor, allUrls)
│   │   ├── stores.js         ← All data (projects, events, docs, members, committees, budget, ptaContact, officerRoles)
│   │   ├── gcal.js           ← Google Calendar live-sync (read-only, public calendar)
│   │   ├── execAuth.js       ← Browser side of /exec sign-in: config check, verify call, sessionStorage (Part E)
│   │   ├── events.js         ← Shared event helpers (merge, filter, format) — used by both sides
│   │   ├── members.js        ← Shared member helpers (grouping, avatar initials) — used by both sides
│   │   ├── *.test.js         ← Vitest suites, next to what they test
│   │   └── components/
│   │       ├── ContactForm.svelte ← Netlify Forms contact form (no address anywhere)
│   │       ├── Sidebar.svelte    ← Shared left-nav shell (brand, nav items, mobile collapse, optional signed-in-as)
│   │       ├── ExecSignIn.svelte ← Google Sign-In screen ExecShell renders until a session is verified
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
│   └── robots.txt            ← Disallows /exec (a nicety alongside the real sign-in gate — see Public Site vs. /exec)
│
├── tools/                    ← Python CLI scripts + screenshot.py (Playwright site verification)
│   ├── requirements.txt
│   ├── pta.py                ← Umbrella CLI — the menu behind `blam tools`
│   ├── dev.sh                ← Adapter so a `blam` shell function finds this repo
│   ├── lib/                  ← Shared layer every tool builds on
│   │   ├── config.py         ← .env loading + require_env with friendly errors
│   │   ├── console.py        ← One terminal voice (header/ok/warn/die/kv_table)
│   │   ├── tables.py         ← CSV/XLSX reading + column guessing across messy exports
│   │   └── google.py         ← One OAuth flow, token cached in data/ (PTA account)
│   ├── tests/                ← pytest suite for the tools + the blam CLI resolver
│   ├── privacy_audit.py      ← Fails the build if contact details reach dist/
│   ├── privacy_allowlist.txt ← Values allowed to be public, each with a reason
│   ├── vendor_watch.py       ← "Is our free stack still right?" — every ~6 months
│   ├── pdf_extract.py        ← PDF → Markdown/text/JSON + tables as CSV
│   ├── sheets_pull.py        ← Google Sheet (e.g. Form responses) → CSV  [Pattern 3]
│   ├── vendor_contacts.py    ← Read/write vendor directory in a Sheet — the one write-access tool
│   ├── budget_report.py      ← Summarize budget spreadsheet by category
│   ├── roster_import.py      ← Clean and validate a member/volunteer roster
│   ├── minutes_generator.py  ← Generate meeting minutes .docx from a YAML template
│   ├── fundraiser_tracker.py ← Track Read-a-Thon (or any fundraiser) vs. goal
│   └── screenshot.py         ← Full-page screenshots of every route, desktop + mobile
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

### One manifest, three consumers

The individual pages are **not** listed in the shells. They live in `src/lib/routes.json`, which both shells and `tools/screenshot.py` read:

```
src/lib/routes.json
├── PublicShell.svelte    → sidebar nav + <Route> list for shell: "public"
├── ExecShell.svelte      → sidebar nav + <Route> list for shell: "exec"
└── tools/screenshot.py   → the list of URLs to photograph
```

Each entry carries `path` (basepath-relative, for `<Route>`/`<Link>`) and `url` (absolute, for screenshots and any future sitemap). The only thing a shell still declares locally is its `id → component` map, because a component reference can't be serialized into JSON.

This exists because the route list used to be written out three times, so a new page could be navigable but never screenshotted — a failure nothing would report. `src/lib/routes.test.js` enforces the manifest's invariants (unique ids, exec URLs matching the `/exec` basepath, one exact index route per shell).

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | [Svelte 4](https://svelte.dev/) + [Vite 5](https://vitejs.dev/) |
| Routing | [svelte-routing](https://github.com/EmilTholin/svelte-routing) — nested `Router`/`basepath` (see [Routing Architecture](#routing-architecture)) |
| Styling | CSS custom properties (no preprocessor) — brand tokens in `src/styles/app.css` |
| Data | Browser localStorage for `/exec` state; public site reads the same stores read-only (no backend required) |
| Hosting | [Netlify](https://netlify.com) (free tier), config in `netlify.toml` |
| Server-side | One [Netlify Function](https://docs.netlify.com/functions/overview/) (`netlify/functions/verify-exec-access/verify-exec-access.js`) — Node, `google-auth-library` for Google ID-token verification. See [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) |
| Site tests | [Vitest](https://vitest.dev/) — reuses `vite.config.js`, node environment, `src/lib/*.test.js` and `netlify/**/*.test.js` |
| Tool tests | [pytest](https://docs.pytest.org/) — `tools/tests/` |
| Screenshots | [Playwright](https://playwright.dev/) via `tools/screenshot.py` (manages its own preview server); [Pillow](https://python-pillow.org/) for baseline diffing |
| Python | 3.13 via Homebrew; project-local `venv/` |

**Version note:** Vitest is pinned to 3.x because Vitest 4 requires Vite ≥6, and Vite can't move here until the Svelte 5 migration (see [Possible Future Enhancements](#possible-future-enhancements)). `pandas` is pinned to ≥3.0 — pandas 3 made copy-on-write the default and gave strings a real `str` dtype, so 2.x behaves differently enough to matter.

---

## Adding New Content

### New Python tool
1. Create `tools/your_tool.py` with a `click` entry point (`--help` works out of the box)
2. Build on `tools/lib/` — `console` (shared output voice), `config` (`.env`), `tables` (CSV/XLSX + column guessing), `google` (OAuth). Don't re-solve these per tool
3. Register it in `TOOLS` in `tools/pta.py` so `blam tools` lists it
4. Add a test in `tools/tests/` for any non-trivial logic
5. Add any new `pip` packages to `tools/requirements.txt`
6. Document it in the Tools section of this README

### New public page
1. Create `src/routes/public/YourPage.svelte`
2. Add an entry to **`src/lib/routes.json`** (`id`, `shell: "public"`, `path`, `url`, `label`, `svgPath`) — this is the only place the route gets declared; the sidebar nav, the `<Route>`, and the screenshot run all follow from it
3. Import the component in `src/PublicShell.svelte` and add it to that file's `components` map, keyed by the same `id`
4. Reuse `src/lib/events.js`/`members.js`/`stores.js` and the shared components in `src/lib/components/` before writing new logic — that's the DRY layer shared with `/exec`
5. `blam preflight`, then `blam shots --viewport both` and look at it

### New `/exec` page
Same as above with `shell: "exec"`, in `src/routes/exec/` and `src/ExecShell.svelte`. Note `path` stays basepath-relative (`/budget`) while `url` is absolute (`/exec/budget`).

### Update budget data
Export from Quicken → save to `data/budget.xlsx` → run `python tools/budget_report.py`.
To update the in-app budget display, edit the `budgetLines` array in `src/lib/stores.js`.

---

## Environment Variables

Copy `.env.example` → `.env` (never commit `.env`) — **it's the source of truth now**, with a verified setup link and step-by-step for every variable below, kept current as of 2026-08-09. Python tools read `.env` through `tools/lib/config.py`; a missing required value produces instructions, not a traceback. Vite-prefixed (`VITE_`) vars additionally need setting in **Netlify → Project configuration → Environment variables**, because they're baked into the bundle at build time — `.env` alone only covers your own machine, and a missing one there fails *silently*, not with an error. The two `EXEC_ALLOWED_GOOGLE_*` vars need Netlify too, for a different reason: they have no `VITE_` prefix (deliberately, so they never reach the bundle), but the deployed **Netlify Function** that reads them at request time only exists on Netlify — a local-only `.env` never reaches it.

| Variable | Purpose | Set up in | Also set in Netlify? |
|----------|---------|-----------|:---:|
| `VITE_GOOGLE_CALENDAR_ID` | Public PTA Google Calendar ID | [Google Setup → Part A](#part-a--google-calendar-live-sync-events-page-10-min) | ✅ |
| `VITE_GOOGLE_CALENDAR_API_KEY` | Browser-safe key, restricted to Calendar API + this site | [Part A](#part-a--google-calendar-live-sync-events-page-10-min) | ✅ |
| `VITE_GOOGLE_DRIVE_API_KEY` | Browser-safe key, restricted to Drive API + this site | [Part B](#part-b--google-drive-public-folder-browser-side-10-min-one-time) | ✅ |
| `VITE_GOOGLE_DRIVE_PUBLIC_FOLDER_ID` | The Drive folder shared "Anyone with the link" | [Part B](#part-b--google-drive-public-folder-browser-side-10-min-one-time) | ✅ |
| `GOOGLE_CLIENT_ID` | Desktop-app OAuth client ID | [Part C](#part-c--google-drive--sheets-python-tools-15-min-one-time) | — Python-only |
| `GOOGLE_CLIENT_SECRET` | Desktop-app OAuth client secret | [Part C](#part-c--google-drive--sheets-python-tools-15-min-one-time) | — Python-only |
| `GOOGLE_DRIVE_FOLDER_ID` | Reserved for a future Python tool | *(nothing reads this yet — don't confuse with the `PUBLIC_FOLDER_ID` above, a different folder with a different trust model)* | — |
| `VENDOR_SHEET_ID` | Sheet id `vendor_contacts.py` reads/writes | [Part D](#part-d--vendor-contacts-write-access-5-min-one-time) | — Python-only |
| `VITE_GOOGLE_CLIENT_ID` | Web-app OAuth client id for `/exec` Google Sign-In (a *separate* client from `GOOGLE_CLIENT_ID` above) | [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) | ✅ |
| `EXEC_ALLOWED_GOOGLE_DOMAIN` | Workspace domain (`hd` claim) allowed into `/exec` | [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) | ✅ — read by the Function at runtime, not `VITE_`-prefixed |
| `EXEC_ALLOWED_GOOGLE_EMAILS` | Comma-separated email allow-list for `/exec` (the branch that applies today, since the PTA account is plain Gmail) | [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) | ✅ — same as above |

**Removed 2026-08-09:** `SMTP_HOST`/`SMTP_PORT`/`SMTP_USER`/`SMTP_PASS`. Verified via repo-wide search that no tool or page ever read them — a leftover from a pre-Brevo email design that was never built. Keeping them would have sent the next person hunting for Gmail app-password credentials that power nothing. If email-sending gets built, it's Brevo's API key behind a Netlify Function (see [Possible Future Enhancements](#possible-future-enhancements)), not SMTP.

---

## Before Real Launch

A few things were deliberately built as clearly-marked placeholders rather than guessed at:

| What | Where | To fix |
|---|---|---|
| Dues payment button is disabled | `src/routes/public/Dues.svelte` | Pick a platform (GiveBacks, Ohio PTA MemberHub, etc.), then swap in a real link |
| Contact form isn't wired to an inbox yet | Netlify dashboard → Forms → notifications | The form ships with the site, but submissions go nowhere until someone sets the notification address in Netlify. **Do this before launch or messages are lost silently.** Deliberately not in the code — see [Protecting Emails and Privacy](#protecting-emails-and-privacy) |
| ~~PTA Gmail address is published as the Calendar's id~~ **Resolved 2026-08-09** | `VITE_GOOGLE_CALENDAR_ID` | **Board decision: publishing it is fine.** It's the organisation's own inbox, meant to be reachable, and Gmail filters what scrapers send it. The earlier plan to move to a secondary calendar for privacy no longer applies — see [Protecting Emails and Privacy](#protecting-emails-and-privacy) for the one operational reason a secondary calendar is still worth considering |
| Google Calendar API key is unrestricted | Google Cloud Console → Credentials | Verified unrestricted on 2026-08-09: the key works from any origin with no referrer, and it now ships in the live bundle. Restrict it to `roxelpta.netlify.app/*` (plus the custom domain once registered) so it can't be spent against the PTA's quota from elsewhere |
| `roxelpta.org` is unregistered | Any registrar | Confirmed 2026-08-09 — the `.ORG` registry returns "Domain not found", with no NS/A/MX. A previous board let it lapse and it has fully dropped; it was not taken by anyone and there is nothing to recover. Re-register it (~$12–15/yr) **on the PTA's own Google account** ([Whose Account?](#whose-account-the-ptas-not-an-individuals)), turn on auto-renew and registrar lock, then point it at Netlify and update the absolute URLs in `index.html`'s `og:` tags. Put the renewal on the board handoff checklist — a lapsed auto-renew on a departing officer's card is exactly how it was lost |
| Google Calendar API key is public in the bundle | `VITE_GOOGLE_CALENDAR_API_KEY`, inlined at build | Expected (read-only, public calendar), but restrict the key by HTTP referrer in Google Cloud Console so it can't be used against the PTA's quota from elsewhere |
| About page mission/history blurb is placeholder copy | `src/routes/public/About.svelte` | Board should review and replace with the PTA's actual mission statement/history; clearly flagged with a TODO comment and an on-page note, same pattern as the Dues placeholder |

## Possible Future Enhancements

Not built yet — noted here so the idea isn't lost, not because it's scheduled:

- **Include hub-only events in the subscribe feed.** The [subscribe block and QR card](#-calendar-qr--printable-subscribe-code) hand out Google's own `.ics` feed, so events that live only in the hub (added via `/exec` → **+ Add Event**, not in Google Calendar) are not in it. Closing that gap means generating a custom `.ics`, which needs somewhere to serve it from — only worth it if the board actually starts keeping events outside Google Calendar.

- **Per-page link previews.** Every route serves `index.html`, so a texted `/calendar` link previews with the site-wide card from [Social Image](#-social-image--the-card-people-see-when-the-site-is-texted). Giving each page its own title and image needs the HTML to differ per route — either prerendering the public pages at build time, or a Netlify Edge Function rewriting the tags per path. Worth it only if the board starts sharing deep links often enough to notice.

- **Give board members a single logged-in nav instead of two hard-split shells.** The auth half of this is done: `/exec` is now gated by real Google Sign-In, verified server-side by a Netlify Function restricted to the PTA's allow-listed Google account(s) (see [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)) — not the old obscurity-only `noindex` gate. What's left is UI unification: `PublicShell.svelte`/`ExecShell.svelte` (see [Routing Architecture](#routing-architecture)) are still two separate shells with two separate `Router`s, so a signed-in board member still has to navigate to `/exec` directly rather than seeing both public and board content in one merged nav. That's the only remaining piece of this item.

- **Send email from the hub, via a Netlify Function.** Brevo's API key can never ship in a browser bundle, which is exactly why email is Python-tool-only today. A function holding the key server-side would let a "send the newsletter" button exist. Needs the PTA to create a Brevo account first.

- **Upgrade Svelte 4 → 5 (and Vite 5 → 8).** These move together: `vite-plugin-svelte` ≥4 requires Svelte 5, and Vite ≥6 requires that plugin. Svelte 5 still compiles Svelte 4 syntax and ships a migration script (`npx sv migrate svelte-5`), so it can be incremental; `src/main.js` needs `mount()` instead of `new App()`. **The blocker to check first: `svelte-routing` has no Svelte 5 release** (latest is 2.13.0), and the whole [Routing Architecture](#routing-architecture) depends on it — if it doesn't work under Svelte 5, this becomes a router swap too. Take a `blam shots --viewport both` baseline before starting and diff the contact sheets after.

- **Deliberately deferred from the testing foundation:** Svelte *component* tests — only pure logic in `src/lib/` is covered today; `blam shots` is the visual check, and since 2026-08-09 it also diffs against a saved baseline (see [Screenshots as the visual check](#screenshots-as-the-visual-check)).

---

## Appendix: Technical Alternatives (Vendor Watch)

<!-- vendor-watch:last-reviewed 2026-08-09 -->

Everything this project depends on is free *today*. Free tiers change, and a volunteer board is exactly the kind of owner that finds out through a surprise bill or a form that silently stopped delivering. So this is reviewed on a schedule instead of when something breaks.

**The bias is to change nothing.** Migration spends a volunteer's evenings, and those are the scarcest resource here — scarcer than money. "Slightly better" never clears that bar. A move has to be justified by our *reason* having stopped holding, not by something newer existing.

`blam alternatives` reports whether a review is due (every ~6 months) and asks the questions below. `blam preflight` prints a one-line nudge when it's overdue, without blocking anything.

| Layer | What we use | Why it wins today | Credible alternatives | What would make us move |
|---|---|---|---|---|
| Hosting | **Netlify** | Free static hosting, auto-deploy from GitHub, and the account is already required | Cloudflare Pages, GitHub Pages, Vercel | Free tier withdrawn, build minutes cut below our needs, or forms/functions moved behind a paywall |
| Contact form | **Netlify Forms** | No backend, no address published, spam honeypot included, same account | Formspree, Tally, embedded Google Form | Free submission cap drops below real volume, or spam starts getting through |
| Calendar | **Google Calendar** | The board already lives in it; public feed needs no backend | Events hand-kept in `stores.js`; a published `.ics` | API key access restricted or charged |
| Payments | **GiveBacks** | Already in use district-wide; CSV export feeds our tools | **Zeffy** (free for nonprofits), PayPal, Stripe | Fees rise, or CSV export disappears. Zeffy is worth a look whenever payments are next revisited |
| Sign-ups | **SignUpGenius** | Free, parents already know it | Google Forms, Sheets | Free tier becomes ad-choked or capped |
| Email | **Brevo** *(not yet adopted)* | ~300/day free, good API | MailerLite, Buttondown, plain Gmail | Reassess before adopting — nothing depends on it yet |
| Framework | **Svelte 4 + Vite** | Two audiences, shared components, real interactivity in `/exec` | Astro, 11ty, hand-written HTML | See below — this is the one worth genuinely re-asking |
| Tooling | **Python venv** | Standard, no extra install | `uv`, single-file scripts with inline deps | If venv setup keeps blocking non-technical board members in practice |

**The question worth actually re-asking: does this need a framework at all?** The public site is six mostly-static pages. If `/exec` ever moved to a separate tool, the remaining site would be a better fit for plain HTML or a static generator — and *simpler is the whole point of this project*, because the next board inherits whatever we leave. The honest answer today is that `/exec`'s live editing, localStorage state, and shared components justify Svelte. Revisit if that stops being true.

**When something does change,** write the case up here before touching code: what changed (with a date and a source), what staying costs versus moving — **in volunteer hours, not just dollars** — concrete migration steps someone could actually follow, and a recommendation. "Not yet" is a legitimate and usually correct recommendation; record it with its reasoning so the next person doesn't re-litigate it.

After any review, update the `vendor-watch:last-reviewed` marker at the top of this section — that's what `blam alternatives` reads.

---

## Protecting Emails and Privacy

Everything in the bundle is public (see [What Actually Ships](#what-actually-ships)), so privacy here is a design problem, not a settings problem. Three layers, from strongest to weakest:

**1. The site doesn't know the PTA's email address.** The contact form posts to Netlify Forms, which delivers to whatever inbox is set in the Netlify dashboard. There is no address in the source, the bundle, or the rendered HTML — so there is nothing to harvest, and a board handoff changes a dashboard setting rather than code. `src/lib/contact.js` is covered by a test asserting it contains no address at all.

**2. Topics are roles, never people.** A family picks "Treasurer" or "Volunteering"; they never need to know who holds the role, and no individual's name is attached to an inbox. Other pages deep-link in pre-filled (`/contact?topic=committee&about=Garden%20Club`), which preserves the old "email us about this committee" affordance with nothing published.

**3. Personal contact details stay out of the repo entirely.** The `email`/`phone` fields on members in `stores.js` are deliberately empty. The board's own contact details belong in the PTA's Google Contacts or a Drive sheet — reachable by the people who need them, not compiled into a public JavaScript file.

### `blam privacy` — the guarantee is enforced, not remembered

Discipline decays. Someone pastes a real address into `stores.js` to get something working, and eighteen months later it's still deployed and being scraped. So the rule is a build gate:

```bash
blam privacy        # scan the built site (blam preflight runs this too)
```

It scans `dist/` — what Netlify actually publishes — for emails, phone numbers, and street addresses, and **fails** on anything not in `tools/privacy_allowlist.txt` with a written reason. Every allowlist entry must carry a justification; a test enforces that too, because an undocumented exception is how "we'll explain later" becomes permanent.

It scans the **percent-decoded** text as well as the raw text. A URL carries an address as `roxelpta%40gmail.com`, which has no literal `@` for the email pattern to find — so an address inside a link used to scan completely clean. Findings are reported decoded, so one allowlist entry still covers both spellings.

Nothing in the build trips this today: the calendar subscribe links encode the id in the browser at runtime, so `dist/` still holds the plain form. The hole was found while building those links and closed because the *next* encoded address is the one nobody would think to look for — a hardcoded `mailto`-style URL, a prefilled form link, an analytics parameter.

It found three things on its first run that manual review had missed. Two were harmless placeholders. The third was the Google Calendar's id, `roxelpta@gmail.com`, compiled into the bundle.

**The board decided on 2026-08-09 that publishing that address is fine** — it's the organisation's own inbox, it's meant to be reachable, and Gmail filters what a scraper sends it. It's now a deliberate, documented exception in `tools/privacy_allowlist.txt`, not a deferred fix. Don't re-litigate it.

Note what the decision does and doesn't cover. It's about the *address*. There's a separate, operational reason a **secondary calendar** (opaque id `c_…@group.calendar.google.com`) is still worth ten minutes: the site publishes whatever calendar that id names, so if it's the account's *default* calendar, anything anyone ever drops on it — a dentist appointment, a personal reminder — is published to the public site. A dedicated calendar means only things deliberately put there are public. That's a housekeeping argument, not a privacy-of-address one, and it isn't blocking anything.

**Anything genuinely private needs real access control**, which needs server-side verification — that's what [Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time) now gives `/exec` itself. It's still not a reason to relax what goes in `stores.js`: the bundle ships to every visitor regardless of who's signed in (see [What Actually Ships](#what-actually-ships)).

---

## Keeping This README Current

**This README is the primary prompt reference for the project.** Every Claude session starts here. Keep it accurate.

| When this changes… | Update this README section |
|--------------------|---------------------------|
| A new Python tool is added | [Using the Python Tools](#using-the-python-tools) — and register it in `tools/pta.py` |
| A new Svelte route is added | Add it to `src/lib/routes.json` first · [Using the Site](#using-the-site) · [Project Structure](#project-structure) |
| Logic gains a test, or a suite changes | [Testing](#testing) |
| A dependency is upgraded or pinned | [Tech Stack](#tech-stack) version note — and if the new version postdates the AI's training data, read its release notes before writing code against it |
| A free tier changes, or a service is swapped | [Appendix: Technical Alternatives](#appendix-technical-alternatives-vendor-watch) — write the case up, then bump its `last-reviewed` marker |
| Anything touches contact details or `stores.js` | Run `blam privacy`. If it fails, fix the source — allowlist only with a written reason ([Protecting Emails and Privacy](#protecting-emails-and-privacy)) |
| A new third-party service is adopted | [Integration Policy — Need → Free Tool Map](#need--free-tool-map) |
| A new `.env` variable is required | [Environment Variables](#environment-variables) and `.env.example` (which now carries the verified setup steps) — **and add it in Netlify → Project configuration → Environment variables** if it's `VITE_`-prefixed (or the deployed build silently ships without it) **or if a Netlify Function reads it** (or the deployed function silently 500s — a local-only `.env` never reaches it either) |
| Branding, the site name, or the mascot changes | Run `blam tools og` and commit `static/og-image.png` ([Social Image](#-social-image--the-card-people-see-when-the-site-is-texted)) · mascot geometry lives in `tools/lib/mascot.py` |
| Deployment or hosting changes | [Publishing to Netlify](#publishing-to-netlify) |
| Architecture decisions are made | [Integration Policy](#integration-policy--no-new-infrastructure-rule) · [Tech Stack](#tech-stack) |
| A board position or contact changes | Update `src/lib/stores.js` (members array, serviceHistory) — not the README |
| A committee is added, renamed, or archived | Use the **⚙ Committees** panel in the Members page — persisted in localStorage (`pta_committees`). New committees get a blank `description`; add one in `stores.js` so the public About page (see [Using the Site](#using-the-site)) doesn't show an empty card |
| An officer role's duties change | Edit the `officerRoles` array in `src/lib/stores.js` — powers the About page's Executive Board section |
| A new `blam` command is added | [Using blam (No AI Needed)](#using-blam-no-ai-needed) command table, the usage comment at the top of the `blam` script, the `CANONICAL` list, and a phrase or two in `SYNONYMS` so plain English reaches it |
| A backlog item gets resolved (a `blam` session, or otherwise) | Update or remove its row/bullet in [Before Real Launch](#before-real-launch) or [Possible Future Enhancements](#possible-future-enhancements) — don't let a finished item linger in the backlog |

**Standing rule for Claude:** After completing any task that adds a tool, page, integration, or policy, check whether the README needs updating and do it in the same response. Do not leave the README stale.

**Length budget:** Keep this file under ~2000 lines (`wc -l README.md`). It's ~1075 lines as of this update. If a change would push it over, trim first — tighten prose, drop redundant examples, or move deep one-time-setup detail into a linked file under `docs/` with a short pointer left here — rather than let it grow unbounded. Every `blam` session checks this as its last step (see `.claude/skills/blam.md`).

---

*Last updated: August 2026 (blam 4 — real Google Sign-In auth-gating for `/exec`: the repo's first Netlify Function (`netlify/functions/verify-exec-access/verify-exec-access.js`, Pattern 4) verifies a Google ID token server-side and checks it against an allow-listed domain/email list; `src/lib/execAuth.js` + `ExecSignIn.svelte` on the browser side; `ExecShell.svelte` gates on three states (unconfigured/signin/authed) and falls back to today's exact obscurity-only behavior, plus a visible notice, until the one-time Google Cloud Console setup ([Part E](#part-e--google-sign-in-for-exec-browser--netlify-function-20-min-one-time)) is done; `Sidebar.svelte` gained optional signed-in-as/sign-out display; new deps `google-auth-library` + `netlify-cli`, new `.nvmrc`/`.netlifyignore`; nav unification (the other half of the old "merge public/exec" item) intentionally left for a later session; blam 3 — baseline visual-regression diffing for `blam shots`: `--update-baseline`/`--no-diff`/`--diff-threshold`, per-page diff images and contact-sheet badges, Pillow added as a direct dependency; stale "officer personal emails in the bundle" row removed from Before Real Launch, since resolved; blam 2 — calendar subscribe links on `/calendar`, `blam tools qr` printable QR card with the tiger mascot, `blam tools og` + link-preview meta tags, shared mascot geometry, percent-decoding fix in `blam privacy`; board decision to publish the PTA inbox, and `roxelpta.org` confirmed unregistered; Google Drive public-folder sync on the Documents page, `.env.example` rewritten with verified setup steps for every variable, dead `SMTP_*` vars removed, `blam shots`' IPv6 readiness-check bug fixed) · Roxboro Elementary PTA, Cleveland Heights, OH · EIN 34-6559674*
