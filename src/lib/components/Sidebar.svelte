<script>
  import { Link } from 'svelte-routing'

  /**
   * Shared left-nav shell used by both the public site and /exec.
   * Each shell passes its own brand text, nav items, and quick links;
   * `Link` paths resolve against whichever Router (basepath) this is nested in.
   */
  export let brandName = 'RoxEl PTA'
  export let brandSub = 'Cleveland Heights, OH'
  export let brandHref = '/'
  export let navItems = []      // [{ path, label, svgPath, exact }]
  export let quickLinks = []    // [{ href, label, svgPath }]
  export let footerText = ''
  export let mascot = '🐯'
  // Set by ExecShell.svelte once real sign-in is configured and verified
  // (see src/lib/execAuth.js) — no-ops here otherwise, so PublicShell (which
  // never passes these) renders exactly as before.
  export let signedInAs = ''
  export let onSignOut = null

  let mobileOpen = false

  function navProps(item) {
    return ({ isCurrent, isPartiallyCurrent }) => ({
      class: `sidebar-link${(item.exact ? isCurrent : isPartiallyCurrent) ? ' active' : ''}`,
    })
  }

  function splitPaths(svgPath) {
    return svgPath.split(' M').map((p, i) => (i === 0 ? p : 'M' + p))
  }

  function closeMobile() { mobileOpen = false }
</script>

<button class="mobile-toggle" aria-label="Toggle navigation" aria-expanded={mobileOpen} on:click={() => (mobileOpen = !mobileOpen)}>
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20">
    <path d="M3 6h18M3 12h18M3 18h18"/>
  </svg>
  <span>Menu</span>
</button>

<aside class="sidebar" class:mobile-open={mobileOpen}>
  <div class="sidebar-header">
    <Link to={brandHref} class="sidebar-brand-link" on:click={closeMobile}>
      <div class="sidebar-mascot" aria-hidden="true">{mascot}</div>
      <div class="sidebar-brand">
        <span class="sidebar-name">{brandName}</span>
        <span class="sidebar-sub">{brandSub}</span>
      </div>
    </Link>
  </div>

  <nav class="sidebar-nav" aria-label="Primary">
    {#each navItems as item}
      <Link to={item.path} getProps={navProps(item)} on:click={closeMobile}>
        <svg class="nav-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          {#each splitPaths(item.svgPath) as d}
            <path {d}/>
          {/each}
        </svg>
        <span>{item.label}</span>
      </Link>
    {/each}
  </nav>

  {#if quickLinks.length}
    <div class="sidebar-divider"></div>
    <div class="sidebar-section-label">Quick Links</div>
    <div class="sidebar-nav">
      {#each quickLinks as ql}
        <a class="sidebar-link ext" href={ql.href} target="_blank" rel="noopener">
          <svg class="nav-svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            {#each splitPaths(ql.svgPath) as d}
              <path {d}/>
            {/each}
          </svg>
          <span>{ql.label}</span>
        </a>
      {/each}
    </div>
  {/if}

  {#if signedInAs}
    <div class="sidebar-account">
      <span class="sidebar-account-email" title={signedInAs}>Signed in as {signedInAs}</span>
      {#if onSignOut}
        <button type="button" class="sidebar-signout" on:click={onSignOut}>Sign out</button>
      {/if}
    </div>
  {/if}

  {#if footerText}
    <div class="sidebar-footer"><span>{footerText}</span></div>
  {/if}
</aside>

{#if mobileOpen}
  <div class="sidebar-scrim" on:click={closeMobile} role="presentation"></div>
{/if}

<style>
  .mobile-toggle {
    display: none;
    align-items: center;
    gap: 0.4rem;
    position: fixed;
    top: 0.75rem;
    left: 0.75rem;
    z-index: 60;
    background: var(--brand-black);
    color: #fff;
    border: none;
    border-radius: var(--radius);
    padding: 0.5rem 0.75rem;
    font-size: 0.8rem;
    font-weight: 600;
    cursor: pointer;
  }

  .sidebar {
    width: var(--sidebar-width);
    min-width: var(--sidebar-width);
    background: var(--sidebar-bg);
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    overflow-x: hidden;
    padding-bottom: 1rem;
  }

  .sidebar-header {
    padding: 1rem .9rem .85rem;
    border-bottom: 1px solid var(--sidebar-border);
    margin-bottom: .5rem;
  }
  :global(.sidebar-brand-link) {
    display: flex;
    align-items: center;
    gap: .65rem;
    text-decoration: none;
  }
  .sidebar-mascot { width: 34px; height: 34px; flex-shrink: 0; font-size: 1.5rem; line-height: 34px; text-align: center; }

  .sidebar-brand  { display: flex; flex-direction: column; min-width: 0; }
  .sidebar-name   { color: var(--sidebar-text-hi); font-size: .92rem; font-weight: 700; line-height: 1.2; white-space: nowrap; }
  .sidebar-sub    { color: var(--sidebar-text); font-size: .68rem; opacity: .8; white-space: nowrap; }

  .sidebar-section-label {
    font-size: .62rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: var(--sidebar-text);
    opacity: .6;
    padding: .7rem .9rem .2rem;
  }

  .sidebar-nav { display: flex; flex-direction: column; gap: 1px; padding: 0 .5rem; }

  :global(.sidebar-link) {
    display: flex;
    align-items: center;
    gap: .55rem;
    padding: .55rem .6rem;
    border-radius: 6px;
    color: var(--sidebar-text);
    text-decoration: none;
    font-size: .87rem;
    font-weight: 500;
    transition: background .12s, color .12s;
    cursor: pointer;
  }
  :global(.sidebar-link:hover) { background: var(--sidebar-hover); color: var(--sidebar-text-hi); }
  :global(.sidebar-link.active) {
    background: var(--sidebar-active);
    color: var(--sidebar-active-text);
    font-weight: 700;
  }
  :global(.sidebar-link.ext) { opacity: .75; font-size: .82rem; }
  :global(.sidebar-link.ext:hover) { opacity: 1; }

  .nav-svg {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
    opacity: .9;
  }

  .sidebar-divider { height: 1px; background: var(--sidebar-border); margin: .6rem .75rem; }

  .sidebar-account {
    margin-top: auto;
    padding: .75rem .9rem 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: .5rem;
    border-top: 1px solid var(--sidebar-border);
    padding-top: .75rem;
  }
  .sidebar-account-email {
    font-size: .7rem;
    color: var(--sidebar-text);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .sidebar-signout {
    flex-shrink: 0;
    background: none;
    border: 1px solid var(--sidebar-border);
    border-radius: 6px;
    color: var(--sidebar-text-hi);
    font-size: .68rem;
    font-weight: 600;
    padding: .25rem .5rem;
    cursor: pointer;
  }
  .sidebar-signout:hover { background: var(--sidebar-hover); }

  .sidebar-footer {
    margin-top: auto;
    padding: .75rem .9rem 0;
    font-size: .67rem;
    color: var(--sidebar-text);
    opacity: .5;
  }

  .sidebar-scrim {
    display: none;
  }

  /* ── Mobile: collapse to an off-canvas drawer under a hamburger toggle ── */
  @media (max-width: 720px) {
    .mobile-toggle { display: inline-flex; }

    .sidebar {
      position: fixed;
      inset: 0 auto 0 0;
      transform: translateX(-100%);
      transition: transform 0.2s ease;
      z-index: 50;
      padding-top: 3.5rem;
      box-shadow: var(--shadow-lg);
    }
    .sidebar.mobile-open { transform: translateX(0); }

    .sidebar-scrim {
      display: block;
      position: fixed;
      inset: 0;
      background: rgba(0,0,0,0.4);
      z-index: 40;
    }
  }
</style>
