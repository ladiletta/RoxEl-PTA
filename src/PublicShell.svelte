<script>
  import { Router, Route } from 'svelte-routing'
  import Sidebar from '$lib/components/Sidebar.svelte'
  import Home      from '$routes/public/Home.svelte'
  import Calendar  from '$routes/public/Calendar.svelte'
  import Volunteer from '$routes/public/Volunteer.svelte'
  import Dues      from '$routes/public/Dues.svelte'
  import About     from '$routes/public/About.svelte'
  import Contact   from '$routes/public/Contact.svelte'

  const navItems = [
    { path: '/',          label: 'Home',        svgPath: 'M3 9l9-7 9 7v11a2 2 0 01-2 2H5a2 2 0 01-2-2z M9 22V12h6v10', exact: true },
    { path: '/calendar',  label: 'Calendar',    svgPath: 'M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01' },
    { path: '/volunteer', label: 'Volunteer',   svgPath: 'M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2 M9 11a4 4 0 100-8 4 4 0 000 8z M23 21v-2a4 4 0 00-3-3.87 M16 3.13a4 4 0 010 7.75' },
    { path: '/dues',      label: 'Pay Dues',    svgPath: 'M12 2v20M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6' },
    { path: '/about',     label: 'About',       svgPath: 'M12 22c5.523 0 10-4.477 10-10S17.523 2 12 2 2 6.477 2 12s4.477 10 10 10z M12 16v-4 M12 8h.01' },
    { path: '/contact',   label: 'Contact / Help', svgPath: 'M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z' },
  ]

  const quickLinks = [
    { href: 'https://www.signupgenius.com', label: 'SignUpGenius', svgPath: 'M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7 M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z' },
    { href: 'https://app.givebacks.com',    label: 'GiveBacks',    svgPath: 'M3 10h18M7 15h1m4 0h1m-7 4h12a3 3 0 003-3V8a3 3 0 00-3-3H6a3 3 0 00-3 3v8a3 3 0 003 3z' },
  ]
</script>

<Router basepath="/">
  <div class="app-shell">
    <Sidebar
      brandName="Roxboro PTA"
      brandSub="Cleveland Heights, OH"
      brandHref="/"
      {navItems}
      {quickLinks}
      footerText="Roxboro Elementary School"
    />
    <main class="app-content" id="main-content">
      <Route path="/"          component={Home}      />
      <Route path="/calendar"  component={Calendar}  />
      <Route path="/volunteer" component={Volunteer} />
      <Route path="/dues"      component={Dues}      />
      <Route path="/about"     component={About}     />
      <Route path="/contact"   component={Contact}   />
    </main>
  </div>
</Router>
