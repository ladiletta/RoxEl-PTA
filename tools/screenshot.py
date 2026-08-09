#!/usr/bin/env python3
"""
screenshot.py — Capture full-page screenshots of every route in the PTA Hub.

Usage:
    python tools/screenshot.py                    # capture all pages → screenshots/
    python tools/screenshot.py --page dashboard   # single page
    python tools/screenshot.py --url http://localhost:5173 --out screenshots/

The script waits for Svelte hydration, then scrolls to load all lazy content
before snapping a full-page screenshot.
"""

import asyncio
import sys
from pathlib import Path

try:
    import click
    from playwright.async_api import async_playwright
except ImportError:
    print("Run: pip install -r tools/requirements.txt", file=sys.stderr)
    sys.exit(1)

ROUTES = [
    # Public site
    ("home",           "/"),
    ("calendar",       "/calendar"),
    ("volunteer",      "/volunteer"),
    ("dues",           "/dues"),
    ("about",          "/about"),
    ("contact",        "/contact"),
    # /exec — board operations hub
    ("exec-dashboard", "/exec"),
    ("exec-projects",  "/exec/projects"),
    ("exec-events",    "/exec/events"),
    ("exec-documents", "/exec/documents"),
    ("exec-budget",    "/exec/budget"),
    ("exec-members",   "/exec/members"),
    ("exec-guide",     "/exec/guide"),
]

async def shoot(page, url: str, out: Path, width: int = 1280):
    """Navigate to URL, wait for content, take full-page screenshot."""
    await page.goto(url, wait_until="networkidle")
    await page.wait_for_timeout(600)          # let Svelte finish rendering
    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    await page.wait_for_timeout(300)
    await page.evaluate("window.scrollTo(0, 0)")
    await page.wait_for_timeout(200)
    await page.screenshot(path=str(out), full_page=True)
    print(f"  ✓  {out.name}")


async def run(base_url: str, out_dir: Path, pages: list[tuple[str, str]], width: int):
    out_dir.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        browser = await pw.chromium.launch()
        ctx     = await browser.new_context(viewport={"width": width, "height": 900})
        pg      = await ctx.new_page()

        # Prime localStorage with seed data so pages aren't empty
        await pg.goto(base_url, wait_until="networkidle")
        await pg.wait_for_timeout(800)

        for name, path in pages:
            url = f"{base_url.rstrip('/')}{path}"
            out = out_dir / f"{name}.png"
            await shoot(pg, url, out, width)

        await browser.close()


@click.command()
@click.option("--url",   default="http://localhost:5173", show_default=True)
@click.option("--out",   default="screenshots", show_default=True)
@click.option("--page",  default=None, help="Capture only this page (e.g. dashboard)")
@click.option("--width", default=1280, show_default=True)
def main(url: str, out: str, page: str | None, width: int):
    """Capture full-page screenshots of the PTA Hub."""
    targets = ROUTES if not page else [(r, p) for r, p in ROUTES if r == page]
    if not targets:
        click.echo(f"Unknown page '{page}'. Choose from: {[r for r,_ in ROUTES]}")
        raise SystemExit(1)
    click.echo(f"Shooting {len(targets)} page(s) → {out}/")
    asyncio.run(run(url, Path(out), targets, width))
    click.echo("Done.")


if __name__ == "__main__":
    main()
