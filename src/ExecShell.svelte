<script>
  import { onMount } from 'svelte'
  import { Router, Route } from 'svelte-routing'
  import Sidebar from '$lib/components/Sidebar.svelte'
  import ExecSignIn from '$lib/components/ExecSignIn.svelte'
  import { isExecAuthConfigured, loadSession, clearSession } from '$lib/execAuth.js'
  import { routesFor } from '$lib/routes.js'
  import Dashboard  from '$routes/exec/Dashboard.svelte'
  import Projects   from '$routes/exec/Projects.svelte'
  import Documents  from '$routes/exec/Documents.svelte'
  import Events     from '$routes/exec/Events.svelte'
  import Budget     from '$routes/exec/Budget.svelte'
  import Members    from '$routes/exec/Members.svelte'
  import Guide      from '$routes/exec/Guide.svelte'

  // Nav order, labels, icons, and paths all come from src/lib/routes.json —
  // this map is the only thing that has to live here, because a component
  // reference can't be serialized into JSON.
  const components = {
    'exec-dashboard': Dashboard, 'exec-projects':  Projects,
    'exec-events':    Events,    'exec-documents': Documents,
    'exec-budget':    Budget,    'exec-members':   Members,
    'exec-guide':     Guide,
  }

  const navItems = routesFor('exec')

  const quickLinks = [
    { href: 'https://app.givebacks.com',        label: 'GiveBacks',    svgPath: 'M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z' },
    { href: 'https://www.signupgenius.com',      label: 'SignUpGenius', svgPath: 'M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7 M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z' },
    { href: 'https://drive.google.com',          label: 'Google Drive', svgPath: 'M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.8 19.79 19.79 0 01.14 1.19 2 2 0 012.11 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.1a16 16 0 006 6l.46-.46a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z' },
    { href: 'https://scholastic.com/bookfairs',  label: 'Book Fairs',   svgPath: 'M4 19.5A2.5 2.5 0 016.5 17H20 M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z' },
  ]

  // /exec is unlisted (no public nav link) — kept out of search results as a
  // lightweight nicety alongside the real gate below, not instead of it.
  onMount(() => {
    const meta = document.createElement('meta')
    meta.name = 'robots'
    meta.content = 'noindex, nofollow'
    document.head.appendChild(meta)
    return () => document.head.removeChild(meta)
  })

  // Real, server-verified sign-in gate (README → Part E; src/lib/execAuth.js;
  // netlify/functions/verify-exec-access/verify-exec-access.js). Three states:
  //   'unconfigured' — VITE_GOOGLE_CLIENT_ID isn't set yet (Part E not done).
  //                    Falls back to today's exact behavior — full access,
  //                    nothing hidden — plus a visible notice, so nobody
  //                    gets silently locked out mid-rollout and nobody is
  //                    misled into thinking this is already secured.
  //   'signin'       — configured, but no valid session yet.
  //   'authed'       — configured and verified; session tracked in
  //                    sessionStorage, good until Google's own token exp.
  let authState = isExecAuthConfigured() ? 'signin' : 'unconfigured'
  let signedInAs = ''

  onMount(() => {
    if (!isExecAuthConfigured()) return
    const session = loadSession()
    if (session) {
      authState = 'authed'
      signedInAs = session.email
    }
  })

  function handleVerified(event) {
    authState = 'authed'
    signedInAs = event.detail.email
  }

  function handleSignOut() {
    clearSession()
    authState = 'signin'
    signedInAs = ''
  }
</script>

{#if authState === 'signin'}
  <ExecSignIn on:verified={handleVerified} />
{:else}
  <Router basepath="/exec">
    <div class="app-shell">
      <Sidebar
        brandName="RoxEl PTA · Board"
        brandSub="Cleveland Heights, OH"
        brandHref="/"
        {navItems}
        {quickLinks}
        footerText="2026–27 School Year"
        signedInAs={authState === 'authed' ? signedInAs : ''}
        onSignOut={authState === 'authed' ? handleSignOut : null}
      />
      <main class="app-content" id="main-content">
        {#if authState === 'unconfigured'}
          <div class="warning-callout" style="margin-bottom: var(--space-xl)">
            Sign-in isn't set up for this board hub yet — anyone with this link can view it. See README → Part E to turn on real access control.
          </div>
        {/if}
        {#each navItems as route (route.id)}
          <Route path={route.path} component={components[route.id]} />
        {/each}
      </main>
    </div>
  </Router>
{/if}
