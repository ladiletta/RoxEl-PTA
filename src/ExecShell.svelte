<script>
  import { onMount } from 'svelte'
  import { Router, Route } from 'svelte-routing'
  import Sidebar from '$lib/components/Sidebar.svelte'
  import Dashboard  from '$routes/exec/Dashboard.svelte'
  import Projects   from '$routes/exec/Projects.svelte'
  import Documents  from '$routes/exec/Documents.svelte'
  import Events     from '$routes/exec/Events.svelte'
  import Budget     from '$routes/exec/Budget.svelte'
  import Members    from '$routes/exec/Members.svelte'
  import Guide      from '$routes/exec/Guide.svelte'

  const navItems = [
    { path: '/',          label: 'Dashboard', svgPath: 'M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z M9 22V12h6v10', exact: true },
    { path: '/projects',  label: 'Projects',  svgPath: 'M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2 M9 5a2 2 0 002 2h2a2 2 0 002-2 M9 5a2 2 0 012-2h2a2 2 0 012 2 M9 12h6 M9 16h4' },
    { path: '/events',    label: 'Events',    svgPath: 'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01' },
    { path: '/documents', label: 'Documents', svgPath: 'M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z M14 2v6h6 M16 13H8 M16 17H8 M10 9H8' },
    { path: '/budget',    label: 'Budget',    svgPath: 'M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6' },
    { path: '/members',   label: 'Members',   svgPath: 'M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2 M9 11a4 4 0 100-8 4 4 0 000 8z M23 21v-2a4 4 0 00-3-3.87 M16 3.13a4 4 0 010 7.75' },
    { path: '/guide',     label: 'Ops Guide', svgPath: 'M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z M22 3h-6a4 4 0 00-4 4v14a3 3 0 013-3h7z' },
  ]

  const quickLinks = [
    { href: 'https://app.givebacks.com',        label: 'GiveBacks',    svgPath: 'M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z' },
    { href: 'https://www.signupgenius.com',      label: 'SignUpGenius', svgPath: 'M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7 M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z' },
    { href: 'https://drive.google.com',          label: 'Google Drive', svgPath: 'M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.8 19.79 19.79 0 01.14 1.19 2 2 0 012.11 1h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.91 8.1a16 16 0 006 6l.46-.46a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 16.92z' },
    { href: 'https://scholastic.com/bookfairs',  label: 'Book Fairs',   svgPath: 'M4 19.5A2.5 2.5 0 016.5 17H20 M6.5 2H20v20H6.5A2.5 2.5 0 014 19.5v-15A2.5 2.5 0 016.5 2z' },
  ]

  // /exec is unlisted (no public nav link) but not authenticated — keep it out
  // of search results as a lightweight privacy nicety, not real security.
  onMount(() => {
    const meta = document.createElement('meta')
    meta.name = 'robots'
    meta.content = 'noindex, nofollow'
    document.head.appendChild(meta)
    return () => document.head.removeChild(meta)
  })
</script>

<Router basepath="/exec">
  <div class="app-shell">
    <Sidebar
      brandName="RoxEl PTA · Board"
      brandSub="Cleveland Heights, OH"
      brandHref="/"
      {navItems}
      {quickLinks}
      footerText="2026–27 School Year"
    />
    <main class="app-content" id="main-content">
      <Route path="/"          component={Dashboard} />
      <Route path="/projects"  component={Projects}  />
      <Route path="/events"    component={Events}    />
      <Route path="/documents" component={Documents} />
      <Route path="/budget"    component={Budget}    />
      <Route path="/members"   component={Members}   />
      <Route path="/guide"     component={Guide}     />
    </main>
  </div>
</Router>
