<script>
  import { Router, Route } from 'svelte-routing'
  import Sidebar from '$lib/components/Sidebar.svelte'
  import { routesFor } from '$lib/routes.js'
  import Home      from '$routes/public/Home.svelte'
  import Calendar  from '$routes/public/Calendar.svelte'
  import Volunteer from '$routes/public/Volunteer.svelte'
  import Dues      from '$routes/public/Dues.svelte'
  import About     from '$routes/public/About.svelte'
  import Contact   from '$routes/public/Contact.svelte'

  // Nav order, labels, icons, and paths all come from src/lib/routes.json —
  // this map is the only thing that has to live here, because a component
  // reference can't be serialized into JSON.
  const components = {
    home: Home, calendar: Calendar, volunteer: Volunteer,
    dues: Dues, about: About, contact: Contact,
  }

  const navItems = routesFor('public')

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
      {#each navItems as route (route.id)}
        <Route path={route.path} component={components[route.id]} />
      {/each}
    </main>
  </div>
</Router>
