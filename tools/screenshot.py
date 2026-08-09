#!/usr/bin/env python3
"""
screenshot.py — Photograph every page of the PTA site, unattended.

Routes come from src/lib/routes.json — the same manifest the Svelte shells
build their nav from — so a new page is never silently missed here.

If nothing is already serving the site, this starts a production preview
server itself, shoots, and shuts it down again. You do not need a second
terminal.

Usage:
    blam shots                          # desktop shots of every page
    blam shots --viewport both          # desktop + mobile (checks the drawer nav)
    blam shots --page calendar          # just one page
    blam shots --url http://localhost:5173   # use a server you already started
    blam shots --update-baseline        # promote this run to the new baseline
    blam shots --no-diff                # skip the baseline-diff step

Output lands in screenshots/<viewport>/ plus screenshots/index.html — a
contact sheet you can open in a browser to review the whole site at once. If
screenshots/baseline/<viewport>/ holds a prior run, each shot is also diffed
against it — see diff_against_baseline() below.
"""

import asyncio
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

try:
    import click
    from PIL import Image, ImageChops, ImageOps
    from playwright.async_api import async_playwright
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

REPO_ROOT     = Path(__file__).resolve().parent.parent
ROUTES_JSON   = REPO_ROOT / "src" / "lib" / "routes.json"
PREVIEW_PORT  = 4173

# Desktop is the design target; mobile is the one that actually exercises the
# sub-720px sidebar drawer, which is where most parent traffic lands.
VIEWPORTS = {
    "desktop": {"width": 1280, "height": 900},
    "mobile":  {"width": 390,  "height": 844},   # iPhone 15-ish
}


def load_routes() -> list[dict]:
    """Read the shared route manifest. Single source of truth with the app."""
    with open(ROUTES_JSON) as f:
        return json.load(f)["routes"]


# ──────────────────────────────────────────────────────────────────────
#  Server management — so `blam shots` is one command, not two terminals
# ──────────────────────────────────────────────────────────────────────

def port_is_open(port: int, host: str = "localhost") -> bool:
    """
    True if something answers on `port`, trying every address `host` resolves
    to (IPv4 and IPv6) rather than just one.

    A plain `socket.socket()` defaults to IPv4 and only ever tried
    127.0.0.1 — Vite's preview server binds IPv6-only `::1` on some machines
    (confirmed on this one, 2026-08-09), so that check reported "never came
    up" for a server that was, in fact, up and serving. `create_connection`
    resolves `host` itself and tries each address, which is the fix.
    """
    try:
        with socket.create_connection((host, port), timeout=0.4):
            return True
    except OSError:
        return False


@contextmanager
def preview_server(port: int):
    """
    Build and serve dist/ on `port`, yielding once it answers. Shuts the
    server down on the way out, even if the screenshot run raises.

    No-ops if something is already listening — that's the `blam dev` case,
    and stealing the port from a running dev server would be rude.
    """
    if port_is_open(port):
        click.echo(f"→ Using the server already on :{port}")
        yield
        return

    click.echo("→ No server running. Building…")
    build = subprocess.run(["npm", "run", "build"], cwd=REPO_ROOT,
                           capture_output=True, text=True)
    if build.returncode != 0:
        raise click.ClickException(
            "Build failed, so there's nothing to screenshot:\n" + build.stderr.strip()
        )

    click.echo(f"→ Starting preview server on :{port}…")
    proc = subprocess.Popen(
        ["npm", "run", "preview", "--", "--port", str(port), "--strictPort"],
        cwd=REPO_ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        start_new_session=True,   # its own process group, so teardown gets vite's children too
    )
    try:
        deadline = time.time() + 60
        while not port_is_open(port):
            if proc.poll() is not None:
                raise click.ClickException(
                    "Preview server exited immediately:\n"
                    + (proc.stderr.read() if proc.stderr else "")
                )
            if time.time() > deadline:
                raise click.ClickException(f"Preview server never came up on :{port}")
            time.sleep(0.25)
        yield
    finally:
        click.echo("→ Stopping preview server")
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            proc.wait(timeout=10)
        except (ProcessLookupError, subprocess.TimeoutExpired):
            proc.kill()


def npm_available() -> bool:
    return subprocess.run(["which", "npm"], capture_output=True).returncode == 0


# ──────────────────────────────────────────────────────────────────────
#  Capture
# ──────────────────────────────────────────────────────────────────────

async def shoot(ctx, base_url: str, route: dict, out_dir: Path) -> tuple[str, bool]:
    """Screenshot one route in its own page. Returns (id, succeeded)."""
    page = await ctx.new_page()
    try:
        await page.goto(f"{base_url.rstrip('/')}{route['url']}", wait_until="networkidle")
        # Wait on the shell's real content rather than a fixed sleep — the app
        # is client-rendered, so "networkidle" alone can beat the first paint.
        await page.wait_for_selector("#main-content", state="visible", timeout=15_000)
        # Nudge lazy/in-view content into rendering before the full-page grab.
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await page.wait_for_timeout(150)
        await page.evaluate("window.scrollTo(0, 0)")
        await page.wait_for_timeout(100)
        await page.screenshot(path=str(out_dir / f"{route['id']}.png"), full_page=True)
        click.echo(f"  ✓  {out_dir.name}/{route['id']}.png")
        return route["id"], True
    except Exception as exc:                               # noqa: BLE001 — report, don't abort the run
        click.echo(f"  ✗  {out_dir.name}/{route['id']}.png — {type(exc).__name__}: {exc}")
        return route["id"], False
    finally:
        await page.close()


async def run(base_url: str, out_root: Path, routes: list[dict],
              viewports: list[str], concurrency: int) -> bool:
    """Shoot every route at every viewport. Returns True if all succeeded."""
    ok = True
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        try:
            for vp in viewports:
                out_dir = out_root / vp
                out_dir.mkdir(parents=True, exist_ok=True)
                ctx = await browser.new_context(viewport=VIEWPORTS[vp])

                # One priming visit per context so localStorage seed data is in
                # place before any page is photographed.
                primer = await ctx.new_page()
                await primer.goto(base_url, wait_until="networkidle")
                await primer.close()

                click.echo(f"\n{vp} ({VIEWPORTS[vp]['width']}px)")
                gate = asyncio.Semaphore(concurrency)

                async def one(route, ctx=ctx, out_dir=out_dir):
                    async with gate:
                        return await shoot(ctx, base_url, route, out_dir)

                results = await asyncio.gather(*(one(r) for r in routes))
                ok = ok and all(succeeded for _, succeeded in results)
                await ctx.close()
        finally:
            await browser.close()
    return ok


# ──────────────────────────────────────────────────────────────────────
#  Baseline diffing — "what actually changed", not a re-scan of everything
# ──────────────────────────────────────────────────────────────────────
#
# A "baseline" is just a saved copy of a prior screenshots/<viewport>/ run,
# kept at screenshots/baseline/<viewport>/. It lives in the gitignored
# screenshots/ tree, same as every other shot — this is a local, per-machine
# comparison, not a committed golden set. It is a *review aid*: nothing here
# ever changes this command's exit code, and `blam preflight` doesn't run
# `shots` at all, so a pixel diff can never fail a build. Font rendering and
# anti-aliasing vary enough across machines that a hard pixel-diff gate would
# need per-page tuning to not be flaky — not worth it for what this buys.

PIXEL_NOISE_FLOOR = 8   # 0–255; per-pixel delta below this doesn't count as "changed"


def diff_against_baseline(current_path: Path, baseline_path: Path, diff_path: Path,
                           threshold_pct: float) -> tuple[str, float | None, Path | None]:
    """
    Compare a freshly captured screenshot against its stored baseline.

    Returns (status, changed_pct, diff_path):
      status is one of "no_baseline", "unchanged", "changed", "size_mismatch".
      changed_pct is the % of pixels that differ (0.0 for identical images),
      or None when there was nothing meaningful to compare. diff_path is only
      returned — and only written to disk — when status is "changed"; a diff
      image for an unchanged page is pure clutter.

    A missing baseline or a size mismatch is a fact to report, not an error
    to raise — a page that hasn't been baselined yet, or that grew a new
    section, should never abort the run.
    """
    if not baseline_path.exists():
        return "no_baseline", None, None

    current  = Image.open(current_path).convert("RGB")
    baseline = Image.open(baseline_path).convert("RGB")

    if current.size != baseline.size:
        return "size_mismatch", None, None

    delta = ImageChops.difference(current, baseline)
    if delta.getbbox() is None:
        return "unchanged", 0.0, None

    # Per-channel max, not .convert("L") — luma-weighting would under-count a
    # pure-blue or pure-red change.
    r, g, b = delta.split()
    worst = ImageChops.lighter(ImageChops.lighter(r, g), b)

    # A noise floor absorbs 1-2 level PNG-reencode / anti-aliasing jitter that
    # isn't a real visual change, distinct from --diff-threshold below (that
    # one decides whether the *aggregate* is big enough to call "changed").
    mask = worst.point(lambda v: 255 if v > PIXEL_NOISE_FLOOR else 0)
    changed = mask.histogram()[255]
    changed_pct = 100 * changed / (current.width * current.height)

    if changed_pct <= threshold_pct:
        return "unchanged", changed_pct, None

    diff_path.parent.mkdir(parents=True, exist_ok=True)
    ImageOps.autocontrast(worst).save(diff_path)
    return "changed", changed_pct, diff_path


DiffResult = tuple[str, float | None, Path | None]


def diff_run(out_root: Path, routes: list[dict], viewports: list[str],
             threshold_pct: float, update_baseline: bool) -> dict[tuple[str, str], DiffResult]:
    """
    Diff (or baseline-promote) every just-captured shot. Skips any route/
    viewport whose capture failed — there's nothing on disk to compare.
    """
    results: dict[tuple[str, str], DiffResult] = {}
    for vp in viewports:
        for route in routes:
            current  = out_root / vp / f"{route['id']}.png"
            if not current.exists():
                continue
            baseline = out_root / "baseline" / vp / f"{route['id']}.png"
            diff_path = out_root / "diff" / vp / f"{route['id']}.png"

            if update_baseline:
                baseline.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(current, baseline)   # plain file copy — cheap, byte-identical
                results[(vp, route["id"])] = ("baseline_updated", None, None)
            else:
                results[(vp, route["id"])] = diff_against_baseline(
                    current, baseline, diff_path, threshold_pct
                )
    return results


def print_diff_summary(diff_results: dict[tuple[str, str], DiffResult], viewports: list[str]) -> None:
    """Terminal recap of diff_run()'s results — the fast path for `blam shots`."""
    if not diff_results:
        return

    if any(status == "baseline_updated" for status, _, _ in diff_results.values()):
        click.echo(f"\nBaseline updated: {len(diff_results)} image(s).")
        return

    click.echo("\nDiff vs baseline:")
    changed_dashboard = False
    for vp in viewports:
        by_status = {}
        changed_bits = []
        for (rvp, rid), (status, pct, _) in diff_results.items():
            if rvp != vp:
                continue
            by_status[status] = by_status.get(status, 0) + 1
            if status == "changed":
                changed_bits.append(f"{rid} {pct:.1f}%")
                if rid == "exec-dashboard":
                    changed_dashboard = True

        bits = []
        if by_status.get("unchanged"):
            bits.append(f"{by_status['unchanged']} unchanged")
        if changed_bits:
            bits.append(f"{len(changed_bits)} changed ({', '.join(changed_bits)})")
        if by_status.get("no_baseline"):
            bits.append(f"{by_status['no_baseline']} no baseline")
        if by_status.get("size_mismatch"):
            bits.append(f"{by_status['size_mismatch']} size mismatch")
        click.echo(f"  {vp}:  " + (" · ".join(bits) if bits else "(nothing captured)"))

    if changed_dashboard:
        click.echo(
            "\nNote: exec-dashboard's time-of-day greeting can show up as a diff "
            "with zero code change — see README → Screenshots as the visual check."
        )


# ──────────────────────────────────────────────────────────────────────
#  Contact sheet — one page a board member can actually review
# ──────────────────────────────────────────────────────────────────────

CONTACT_SHEET_CSS = """
  :root { color-scheme: light dark; }
  body { margin:0; padding:32px; font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
         background:#14161A; color:#f4f5f7; }
  h1 { margin:0 0 4px; font-size:24px; }
  h2 { margin:40px 0 12px; font-size:15px; text-transform:uppercase; letter-spacing:.08em;
       color:#FBDE40; border-bottom:1px solid #2c2f36; padding-bottom:8px; }
  p.sub { margin:0; color:#9aa1ad; font-size:14px; }
  .grid { display:grid; gap:20px; grid-template-columns:repeat(auto-fill,minmax(280px,1fr)); }
  figure { margin:0; background:#1c1f26; border:1px solid #2c2f36; border-radius:10px; overflow:hidden; }
  figure img { display:block; width:100%; height:340px; object-fit:cover; object-position:top;
               background:#fff; }
  figcaption { padding:10px 12px; font-size:13px; display:flex; justify-content:space-between; gap:8px;
               flex-wrap:wrap; align-items:center; }
  figcaption code { color:#9aa1ad; font-size:12px; }
  .badge { font-size:11px; padding:2px 7px; border-radius:99px; white-space:nowrap; }
  .badge-muted { background:#2c2f36; color:#9aa1ad; }
  .badge-ok { background:#1e3a24; color:#7fd48c; }
  .badge-changed { background:#3a2a1e; color:#f2a65a; }
  .badge-changed a { color:inherit; text-decoration:underline; margin-left:6px; }
  .badge-mismatch { background:#3a1e1e; color:#f28a8a; }
"""


def write_contact_sheet(out_root: Path, routes: list[dict], viewports: list[str],
                         diff_results: dict[tuple[str, str], DiffResult] | None = None) -> Path:
    """Write screenshots/index.html — every shot as a labeled thumbnail."""
    stamp = time.strftime("%Y-%m-%d %H:%M")
    diff_results = diff_results or {}
    parts = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Roxboro PTA — site screenshots</title>",
        f"<style>{CONTACT_SHEET_CSS}</style></head><body>",
        "<h1>Roxboro PTA — every page</h1>",
        f"<p class='sub'>Captured {stamp}. Click any image for the full-height version.</p>",
    ]
    for vp in viewports:
        parts.append(f"<h2>{vp} · {VIEWPORTS[vp]['width']}px</h2><div class='grid'>")
        for r in routes:
            shot = out_root / vp / f"{r['id']}.png"
            if not shot.exists():
                continue
            src = f"{vp}/{r['id']}.png"
            parts.append(
                f"<figure><a href='{src}'><img src='{src}' alt='{r['label']}' loading='lazy'></a>"
                f"<figcaption><span>{r['label']}</span>"
                f"{_diff_badge(diff_results.get((vp, r['id'])), vp, r['id'])}"
                f"<code>{r['url']}</code></figcaption></figure>"
            )
        parts.append("</div>")
    parts.append("</body></html>")

    index = out_root / "index.html"
    index.write_text("\n".join(parts))
    return index


def _diff_badge(result: DiffResult | None, vp: str, route_id: str) -> str:
    """The small status pill in each contact-sheet figcaption. Empty string if no diff ran."""
    if result is None:
        return ""
    status, pct, _ = result
    if status == "no_baseline":
        return "<span class='badge badge-muted'>no baseline</span>"
    if status == "baseline_updated":
        return "<span class='badge badge-muted'>baseline updated</span>"
    if status == "unchanged":
        return "<span class='badge badge-ok'>unchanged</span>"
    if status == "size_mismatch":
        return "<span class='badge badge-mismatch'>size mismatch</span>"
    # "changed"
    return (f"<span class='badge badge-changed'>Δ {pct:.1f}%"
            f"<a href='diff/{vp}/{route_id}.png'>diff</a></span>")


# ──────────────────────────────────────────────────────────────────────

@click.command()
@click.option("--url",   default=None,
              help=f"Screenshot a server you already started (default: manage one on :{PREVIEW_PORT})")
@click.option("--out",   default="screenshots", show_default=True)
@click.option("--page",  default=None, help="Capture only this page id (e.g. calendar, exec-budget)")
@click.option("--viewport", type=click.Choice(["desktop", "mobile", "both"]),
              default="desktop", show_default=True)
@click.option("--concurrency", default=4, show_default=True,
              help="How many pages to shoot at once")
@click.option("--update-baseline", is_flag=True,
              help="Promote this run's shots to screenshots/baseline/ — the only way a baseline is set")
@click.option("--no-diff", is_flag=True, help="Skip comparing against screenshots/baseline/")
@click.option("--diff-threshold", default=0.1, show_default=True,
              help="Percent of pixels that must differ before a page is reported \"changed\"")
def main(url: str | None, out: str, page: str | None, viewport: str, concurrency: int,
         update_baseline: bool, no_diff: bool, diff_threshold: float):
    """Capture full-page screenshots of every route in the PTA site."""
    routes = load_routes()

    if page:
        routes = [r for r in routes if r["id"] == page]
        if not routes:
            raise click.ClickException(
                f"Unknown page '{page}'. Choose from: "
                + ", ".join(r["id"] for r in load_routes())
            )

    viewports = ["desktop", "mobile"] if viewport == "both" else [viewport]
    out_root  = REPO_ROOT / out if not Path(out).is_absolute() else Path(out)
    started   = time.time()

    click.echo(f"Shooting {len(routes)} page(s) × {len(viewports)} viewport(s) → {out_root}/")

    if url:
        ok = asyncio.run(run(url, out_root, routes, viewports, concurrency))
    else:
        if not npm_available():
            raise click.ClickException(
                "npm isn't on PATH, so no server can be started.\n"
                "Run this through `blam shots` (which loads nvm), or pass "
                "--url http://localhost:5173 for a server you started yourself."
            )
        with preview_server(PREVIEW_PORT):
            ok = asyncio.run(run(f"http://localhost:{PREVIEW_PORT}", out_root,
                                 routes, viewports, concurrency))

    diff_results = None
    if not no_diff:
        diff_results = diff_run(out_root, routes, viewports, diff_threshold, update_baseline)

    sheet = write_contact_sheet(out_root, routes, viewports, diff_results)
    click.echo(f"\nContact sheet → {sheet}")
    click.echo(f"Done in {time.time() - started:.1f}s.")
    if diff_results:
        print_diff_summary(diff_results, viewports)

    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
