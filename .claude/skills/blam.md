---
name: blam
description: Pick up one coherent chunk of work from the README's open-tasks backlog ("Before Real Launch" and "Possible Future Enhancements") and take it all the way to done — tested, verified, and documented. Triggers on the word "blam" or /blam. Always finishes by running `blam preflight` and updating the README (including keeping it under ~2000 lines).
---

# blam — one complete increment

"blam" names two things on purpose: the `blam` script (check / test / serve /
build / screenshot, usable with no AI — see README → "Using blam") and this
skill, the AI-assisted way through the same project's backlog.

A blam session should land as **one coherent, reviewable increment** — a thing
that is genuinely finished, not a sprawl of half-done edges. Scope it so that
every piece you touch ends the session tested, verified, and documented.

## 0. Open the session

Run `blam alternatives` first. It's cheap, and it reports whether the ~6-month
technical-alternatives review is due.

**If it says a review is due,** that becomes part of this session: work through
its questions, then write the findings into README → *Appendix: Technical
Alternatives* and update the `vendor-watch:last-reviewed` marker. Research the
specifics rather than answering from memory — free-tier terms are exactly the
kind of fact that goes stale.

**Recommend "change nothing" unless our reason stopped holding.** Something
newer existing is not a reason. Migration spends a volunteer's evenings, which
are scarcer than money here. When you do make a case, state what changed (with
a date and source), the cost of staying vs. moving *in volunteer hours*,
concrete migration steps, and a recommendation — and record "not yet" with its
reasoning so nobody re-litigates it next time.

If no review is due, say so in one line and move on to the backlog.

## 1. Find the backlog

Two README sections hold the open tasks — read both before picking:

- **[Before Real Launch](../../README.md#before-real-launch)** — placeholders
  that block this being the real, live PTA site. Bias toward these; but note
  several need a board decision (payment platform, real inbox, mission copy)
  and can't be closed by code alone. Don't invent the board's answers.
- **[Possible Future Enhancements](../../README.md#possible-future-enhancements)**
  — noted but unscheduled. Fair game when nothing above is actionable, or when
  the user's ask maps to one.

If the user's "blam" message names a task, do that one. Otherwise pick what
you can genuinely finish. Don't bundle unrelated items, and don't silently
expand scope mid-task. If an item is too large for one session, carve off the
smallest slice that stands on its own and leave the rest of the row in place,
reworded to reflect what's left.

## 2. Implement it

Normal engineering judgment applies. Before writing new code:

- Reuse `src/lib/stores.js`, `events.js`, `members.js`, and the shared
  components in `src/lib/components/` — that's the DRY layer between `/exec`
  and the public site.
- Respect the [Integration Policy](../../README.md#integration-policy--no-new-infrastructure-rule):
  no database, no separate infrastructure, free SaaS first. Netlify's own free
  primitives are in bounds (the account is already required) — as a credential
  broker or verifier, never as a datastore.
- **New page?** Add it to `src/lib/routes.json` — the single manifest both
  shells and `tools/screenshot.py` read. That is the only place a route gets
  declared.
- **New tool?** Build on `tools/lib/` (`config`, `console`, `tables`,
  `google`) and register it in `tools/pta.py` so `blam tools` lists it.

## 3. Verify — the Definition of Done

A blam is not done because the code exists. It's done when:

1. **Tests cover the logic you added.** New pure logic in `src/lib/` gets a
   `*.test.js` (Vitest); new Python helpers get a test in `tools/tests/`
   (pytest). Cover the boundaries and the failure paths, not just the happy
   path — and prefer tests that pin real behavior over tests that restate the
   implementation.
2. **`blam preflight` passes.** That's svelte-check + Vitest + pytest + a
   production build + the privacy audit. Fix whatever it flags; don't narrate
   around it.
   - The privacy audit fails if an email, phone, or street address reaches
     `dist/`. **Removing it from the source is the fix.** Allowlisting is for
     values genuinely meant to be public, and every entry needs a written
     reason — never allowlist something to make the build go green.
3. **Visual changes are actually looked at.** Run `blam shots --viewport both`
   (it manages its own server) and open `screenshots/index.html`. Mobile is not
   optional — the public site gets real phone traffic and the sidebar collapses
   under 720px.
4. **Dependencies:** if you touched one, check whether it's current, and if a
   version is newer than your training data, read the release notes before
   writing code against it.

## 4. Close out — always, every session

The session is not finished until the README is updated:

1. **Reflect the change.** Move or remove the backlog row you resolved, and
   update wherever the "Keeping This README Current" table says a change like
   this belongs — new routes, tools, env vars, integrations.
2. **Check the length budget.** Run `wc -l README.md`. Over ~2000 lines, trim
   before finishing: tighten prose, collapse redundant examples, or relocate
   deep reference material to a linked file under `docs/` with a pointer left
   behind. Never delete information — relocate it. Re-check after trimming.
3. **Bump the last-updated line** at the bottom.
4. **Report back:** what you picked, what changed, the `blam preflight` result,
   and anything you deliberately left undone and why.

Skipping step 4 is the one way to do a blam session wrong. Even a trivial
change updates the README before the session ends.
