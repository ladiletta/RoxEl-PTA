<script>
  import { onMount } from 'svelte'
  import { Link } from 'svelte-routing'
  import { committees, members, officerRoles, ptaContact } from '$lib/stores.js'
  import { currentExecutiveBoard } from '$lib/members.js'

  onMount(() => { document.title = 'About — Roxboro Elementary PTA' })

  $: board = currentExecutiveBoard($members)
  $: boardByRole = Object.fromEntries(board.map(m => [m.role, m]))

  // "Committees you can join" excludes the Executive Board itself —
  // that's covered in its own section above, filled by election, not sign-up.
  $: joinableCommittees = $committees.filter(c => c.active && c.name !== 'Executive Board')

  function committeeLead(committeeName) {
    return $members.find(m => m.committee === committeeName && (m.serviceHistory || []).some(e => e.current))
  }
</script>

<div class="page-header">
  <div>
    <h1>About Roxboro PTA</h1>
    <p class="page-subtitle">Who we are, how the board works, and where there's room for you.</p>
  </div>
</div>

<!-- TODO(board): replace this placeholder mission/history copy with the PTA's
     actual mission statement and any history the board wants to share —
     see README "Before Real Launch". -->
<div class="card" style="max-width: 780px; margin-bottom: var(--space-xl)">
  <h2 style="margin-bottom: var(--space-sm)">Our Mission</h2>
  <p>
    Roxboro Elementary PTA brings families, teachers, and staff together to support every
    student — through enrichment programs, teacher appreciation, community events, and a
    stronger family voice at the school and district level. We're a chartered unit of Ohio PTA,
    part of the Cleveland Heights-University Heights (CHUH) Council.
  </p>
  <p style="margin-top: var(--space-sm)">
    {ptaContact.meetingSchedule} All Roxboro families, staff, and community members are welcome
    at general meetings — see the <Link to="/calendar">Calendar</Link> for the next date.
  </p>
  <p class="placeholder-note" style="margin-top: var(--space-sm)">
    Mission and history copy above is a placeholder — the board should review and replace it.
  </p>
</div>

<div class="section-title">Executive Board Roles</div>
<p class="section-subtitle">
  Seven officers run the PTA day to day, elected each May for a one-year term (bylaws cap any
  officer at 3 consecutive terms in the same office). Interested in running? The
  <strong>Nominating Committee</strong> forms every January and recruits candidates ahead of the
  May election — reach out via <Link to="/contact">Contact / Help</Link> to get involved.
</p>
<div class="card-grid">
  {#each officerRoles as r}
    {@const holder = boardByRole[r.role]}
    <div class="card-flat role-info-card">
      <div class="role-info-top">
        <h3>{r.role}</h3>
        {#if holder}
          <span class="badge badge-blue">{holder.firstName} {holder.lastName}</span>
        {:else}
          <span class="badge badge-gray">Vacant</span>
        {/if}
      </div>
      <p>{r.description}</p>
    </div>
  {/each}
</div>

<div class="section-title" style="margin-top: var(--space-xl)">Committees</div>
<p class="section-subtitle">
  Committees are open to any PTA member — no election required. Jump in for a single event or
  stick around all year.
</p>
<div class="card-grid">
  {#each joinableCommittees as c}
    {@const lead = committeeLead(c.name)}
    <div class="card-flat role-info-card">
      <div class="role-info-top">
        <h3>{c.name}</h3>
        {#if lead}<span class="badge badge-gold">{lead.firstName} {lead.lastName}</span>{/if}
      </div>
      {#if c.description}<p>{c.description}</p>{/if}
      <!-- Deep-links into the contact form with this committee preselected,
           so "email us about X" works without publishing an address. -->
      <Link class="btn btn-ghost btn-sm" style="margin-top: var(--space-sm)"
            to="/contact?topic=committee&about={encodeURIComponent(c.name)}">
        Get Involved
      </Link>
    </div>
  {/each}
</div>

<div class="info-callout" style="margin-top: var(--space-xl)">
  Not sure where you fit? <Link to="/contact?topic=volunteer">Send us a note</Link>
  or visit <Link to="/volunteer">Volunteer</Link> for open one-off roles that don't require joining a committee.
</div>

<style>
  .section-subtitle {
    color: var(--color-text-muted);
    font-size: 0.9rem;
    max-width: 700px;
    margin: -0.5rem 0 var(--space-md);
  }
  .card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: var(--space-md);
  }
  .role-info-card { display: flex; flex-direction: column; }
  .role-info-top {
    display: flex; align-items: center; justify-content: space-between;
    gap: var(--space-sm); margin-bottom: var(--space-xs);
  }
  .role-info-card h3 { font-size: 1rem; margin: 0; }
  .role-info-card p { font-size: 0.85rem; color: var(--color-text-muted); flex-grow: 1; }
</style>
