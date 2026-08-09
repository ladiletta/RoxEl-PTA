---
name: blam
description: Pick up ONE incremental, scoped chunk of work from the README's open-tasks backlog ("Before Real Launch" and "Possible Future Enhancements") and implement it end to end. Triggers on the word "blam" or /blam. Always finishes by running ./blam preflight and updating the README (including keeping it under ~2000 lines).
---

# blam — incremental backlog session

"blam" names two things on purpose: the `./blam` zsh script (tests / server /
build, usable with no AI — see README → "Using blam (No AI Needed)") and
this skill, which is the AI-assisted way to work through the same project's
backlog. A blam session should feel like a single, complete, reviewable
increment — not a sprawling refactor.

## 1. Find the backlog

The open-tasks backlog lives in two README sections — read both before
picking anything:

- **[Before Real Launch](../../README.md#before-real-launch)** — known
  placeholders that must be resolved before this site is the real, live PTA
  site (payment link, contact inbox, etc.). Bias toward these first; they
  block real launch.
- **[Possible Future Enhancements](../../README.md#possible-future-enhancements)**
  — ideas noted but not scheduled. Fair game if nothing above is actionable
  right now, or the user asked for something that maps to one of these.

If the user's "blam" message names a specific task, do that one. Otherwise
pick the single smallest item you can finish and verify in this session —
don't bundle two backlog items together, and don't silently expand scope
mid-task. If an item is too large for one session (e.g. "merge public/exec
into one logged-in experience"), carve off the smallest useful slice of it
(e.g. just the auth provider decision + a stub) and leave the rest of the
row in place, reworded to reflect what's left.

## 2. Implement it

Normal engineering judgment applies — match existing patterns (see the
main README's Tech Stack, Design System, and Integration Policy sections),
reuse `src/lib/stores.js` / `events.js` / `members.js` before writing new
logic, and respect the [no-database rule](../../README.md#integration-policy--no-database-rule).
If the task touches a new route, add it to `tools/screenshot.py`'s `ROUTES`
too.

## 3. Verify

Run the preflight gate before calling anything done:

```bash
./blam preflight
```

This runs `svelte-check` and a production build. Fix anything it flags.
For visual changes, also start a server (`./blam dev` or `./blam preview`)
in the background and check `./blam shots --page <name>` or a targeted
screenshot.

## 4. Close out — always, every session

A blam session is not finished until the README is updated:

1. **Reflect the change.** Move or remove the backlog row/bullet you just
   resolved (Before Real Launch table, Possible Future Enhancements list,
   or wherever else the "Keeping This README Current" table says a change
   like this should land — new routes, new tools, new env vars, etc.).
2. **Check the length budget.** Run `wc -l README.md`. If it's over ~2000
   lines, trim before finishing: tighten prose, collapse redundant
   examples, or move deep reference material (e.g. a long one-time setup
   walkthrough) out to a linked file under `docs/` with a short pointer
   left in the README — never delete information, relocate it. Re-check
   the count after trimming.
3. **Bump the last-updated line** at the bottom of the README.
4. Report back: which backlog item you picked, what changed, and the
   `./blam preflight` result.

Skipping step 4 is the one way to do a blam session wrong — even a trivial
change updates the README before the session ends.
