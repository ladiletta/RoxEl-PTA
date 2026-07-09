<script>
  import { onMount } from 'svelte'
  import { Link } from 'svelte-routing'
  import { projects, committees } from '$lib/stores.js'

  onMount(() => { document.title = 'Volunteer — Roxboro Elementary PTA' })

  const needsLead = (p) => p.lead === 'TBD' || /vacant/i.test(p.lead || '')

  $: openRoles = $projects.filter(needsLead)
  $: activeCommittees = $committees.filter(c => c.active)
</script>

<div class="page-header">
  <div>
    <h1>Volunteer</h1>
    <p class="page-subtitle">Roxboro runs on parent volunteers — an hour here and there makes a real difference.</p>
  </div>
</div>

<div class="info-callout" style="margin-bottom: var(--space-xl)">
  Most sign-ups (events, chaperones, supply donations) happen on
  <a href="https://www.signupgenius.com" target="_blank" rel="noopener">SignUpGenius</a>.
  Watch the <Link to="/calendar">Calendar</Link> for event-specific sign-up links, or reach out via
  <Link to="/contact">Contact / Help</Link> to ask where help is needed most right now.
</div>

{#if openRoles.length > 0}
  <div class="section-title">Open Volunteer Roles</div>
  <div class="card-grid">
    {#each openRoles as p}
      <div class="card role-card">
        <div class="role-card-top">
          <h3>{p.title}</h3>
          <span class="badge badge-gold">Needs a lead</span>
        </div>
        <p>{p.description}</p>
      </div>
    {/each}
  </div>
{/if}

<div class="section-title" style="margin-top: var(--space-xl)">Committees You Can Join</div>
<div class="card-grid">
  {#each activeCommittees as c}
    <div class="card-flat committee-card">{c.name}</div>
  {/each}
</div>

<style>
  .card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: var(--space-md);
  }
  .role-card { border-top: 4px solid var(--brand-gold); }
  .role-card-top { display: flex; align-items: center; justify-content: space-between; gap: var(--space-sm); margin-bottom: var(--space-xs); }
  .role-card h3 { font-size: 1rem; margin: 0; }
  .role-card p { font-size: 0.85rem; color: var(--color-text-muted); }
  .committee-card { font-weight: 600; font-size: 0.9rem; }
</style>
