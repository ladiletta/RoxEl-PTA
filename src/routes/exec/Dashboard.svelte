<script>
  import { projects, events, documents, members, budgetLines } from '$lib/stores.js'

  // ── Time-aware greeting ──
  const hour = new Date().getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  // ── Derived stats ──
  $: activeProjects   = $projects.filter(p => p.status === 'Active').length
  $: planningProjects = $projects.filter(p => p.status === 'Planning').length
  $: totalDocs        = $documents.length
  $: totalMembers     = $members.length

  // ── Upcoming events ──
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  $: upcoming = $events
    .filter(e => new Date(e.date + 'T00:00:00') >= today)
    .sort((a, b) => new Date(a.date) - new Date(b.date))
    .slice(0, 5)

  // ── Projects needing attention ──
  $: needsAttention = $projects
    .filter(p => p.status !== 'Complete' && p.lead && p.lead.includes('VACANT'))

  // ── Budget snapshot — derived from store ──
  $: totalIncome  = $budgetLines.filter(l => l.type === 'income').reduce((s, l) => s + (l.actual || 0), 0)
  $: totalExpense = $budgetLines.filter(l => l.type === 'expense').reduce((s, l) => s + (l.actual || 0), 0)
  $: netYTD       = totalIncome - totalExpense
  const BANK_BALANCE = 24816   // from March 2026 bank statement; update each month

  const fmt = (n) => n.toLocaleString('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 })

  const catBadge = {
    Fundraising: 'badge-green',
    Events: 'badge-blue',
    Community: 'badge-teal',
    Enrichment: 'badge-purple',
    'Teacher Support': 'badge-coral',
    Governance: 'badge-gold',
  }

  $: stats = [
    { label: 'Active Projects',  value: activeProjects,   color: '#0052CC', href: '/projects',  icon: 'projects'  },
    { label: 'In Planning',       value: planningProjects, color: '#6554C0', href: '/projects',  icon: 'planning'  },
    { label: 'Documents',        value: totalDocs,        color: '#00B8D9', href: '/documents', icon: 'documents' },
    { label: 'Board Members',    value: totalMembers,     color: '#36B37E', href: '/members',   icon: 'members'   },
  ]
</script>

<div class="page-header">
  <div>
    <h1>{greeting} 👋</h1>
    <p class="page-subtitle">Roxboro Elementary PTA · 2025–26 School Year</p>
  </div>
</div>

<!-- ── Stats row ── -->
<div class="stats-grid">
  {#each stats as stat}
    <a class="stat-card card" href={stat.href}>
      <svg class="stat-svg" viewBox="0 0 24 24" fill="none" stroke={stat.color} stroke-width="1.8">
        {#if stat.icon === 'projects'}
          <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
        {:else if stat.icon === 'planning'}
          <rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>
        {:else if stat.icon === 'documents'}
          <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="8" y1="13" x2="16" y2="13"/><line x1="8" y1="17" x2="12" y2="17"/>
        {:else if stat.icon === 'members'}
          <path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 00-3-3.87M16 3.13a4 4 0 010 7.75"/>
        {/if}
      </svg>
      <div class="stat-value" style="color:{stat.color}">{stat.value}</div>
      <div class="stat-label">{stat.label}</div>
    </a>
  {/each}
</div>

<!-- ── Main grid ── -->
<div class="dashboard-grid">

  <!-- Upcoming events -->
  <div class="card">
    <div class="card-head">
      <span class="section-title">Upcoming Events</span>
      <a href="/events" class="card-link">View all →</a>
    </div>
    {#each upcoming as ev}
      <div class="event-row">
        <div class="event-date">
          <span class="event-month">{new Date(ev.date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short' })}</span>
          <span class="event-day">{new Date(ev.date + 'T00:00:00').getDate()}</span>
        </div>
        <div class="event-info">
          <div class="event-title">{ev.title}</div>
          <div class="event-meta">{ev.lead || '—'} · {ev.category}</div>
        </div>
        <span class="badge {catBadge[ev.category] || 'badge-gray'}">{ev.category}</span>
      </div>
    {:else}
      <p class="muted-sm">No upcoming events scheduled.</p>
    {/each}
  </div>

  <!-- Right column -->
  <div class="right-col">

    <!-- Budget snapshot -->
    <div class="card budget-card">
      <div class="card-head">
        <span class="section-title">2025-26 Budget Snapshot</span>
        <a href="/budget" class="card-link">Details →</a>
      </div>
      <div class="budget-rows">
        <div class="budget-row">
          <span class="budget-label">Income (actual)</span>
          <span class="budget-amount income">{fmt(totalIncome)}</span>
        </div>
        <div class="budget-row">
          <span class="budget-label">Expenses (actual)</span>
          <span class="budget-amount expense">{fmt(totalExpense)}</span>
        </div>
        <div class="budget-sep"></div>
        <div class="budget-row">
          <span class="budget-label">Net YTD</span>
          <span class="budget-amount {netYTD >= 0 ? 'income' : 'expense'} bold">{fmt(netYTD)}</span>
        </div>
        <div class="budget-row">
          <span class="budget-label">Bank Balance</span>
          <span class="budget-amount bold">{fmt(BANK_BALANCE)}</span>
        </div>
      </div>
      <p class="muted-sm" style="margin-top:.5rem">As of Mar 2026 · Source: Quicken / GiveBacks</p>
    </div>

    <!-- Needs attention -->
    {#if needsAttention.length > 0}
    <div class="card alert-card">
      <div class="card-head">
        <span class="section-title">⚠ Needs Attention</span>
      </div>
      {#each needsAttention as p}
        <div class="alert-row">
          <div class="alert-dot"></div>
          <div>
            <div class="alert-title">{p.title}</div>
            <div class="alert-sub">{p.lead}</div>
          </div>
        </div>
      {/each}
    </div>
    {/if}

    <!-- Quick links -->
    <div class="card">
      <div class="section-title" style="margin-bottom:.75rem">Quick Actions</div>
      <div class="quick-links">
        <a href="/projects"  class="btn btn-primary quick-btn">+ New Project</a>
        <a href="/events"    class="btn btn-teal quick-btn">+ Add Event</a>
        <a href="/documents" class="btn btn-ghost quick-btn">Upload Doc</a>
        <a href="/members"   class="btn btn-ghost quick-btn">Add Member</a>
      </div>
    </div>

  </div>
</div>

<style>
  /* ── Stats ── */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
  }
  @media (max-width: 800px) { .stats-grid { grid-template-columns: repeat(2, 1fr); } }

  .stat-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    text-decoration: none;
    color: var(--color-text);
    padding: 1.5rem 1rem 1.25rem;
    gap: .35rem;
    transition: box-shadow .2s, transform .15s;
    border-radius: var(--radius-lg);
  }
  .stat-card:hover { box-shadow: var(--shadow-md); transform: translateY(-3px); }

  .stat-svg   { width: 2rem; height: 2rem; margin-bottom: .25rem; opacity: .85; }
  .stat-value { font-size: 2.5rem; font-weight: 800; line-height: 1; }
  .stat-label { font-size: .78rem; color: var(--color-text-muted); font-weight: 500; }

  /* ── Dashboard grid ── */
  .dashboard-grid {
    display: grid;
    grid-template-columns: 1fr 320px;
    gap: 1.25rem;
    align-items: start;
  }
  @media (max-width: 900px) { .dashboard-grid { grid-template-columns: 1fr; } }
  .right-col { display: flex; flex-direction: column; gap: 1.25rem; }

  /* ── Card head ── */
  .card-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
  }
  .card-link { font-size: .8rem; color: var(--color-primary-lt); text-decoration: none; }
  .card-link:hover { text-decoration: underline; }

  /* ── Events ── */
  .event-row {
    display: flex;
    align-items: center;
    gap: .75rem;
    padding: .6rem 0;
    border-top: 1px solid var(--color-border);
  }
  .event-date {
    display: flex;
    flex-direction: column;
    align-items: center;
    min-width: 38px;
    background: var(--color-bg);
    border-radius: 6px;
    padding: .25rem .4rem;
    text-align: center;
    flex-shrink: 0;
  }
  .event-month { font-size: .58rem; font-weight: 800; text-transform: uppercase; color: var(--color-coral); letter-spacing: .04em; }
  .event-day   { font-size: 1.2rem; font-weight: 800; line-height: 1.1; color: var(--color-text); }
  .event-info  { flex: 1; min-width: 0; }
  .event-title { font-size: .875rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .event-meta  { font-size: .73rem; color: var(--color-text-muted); }

  /* ── Budget card ── */
  .budget-card { border-top: 3px solid var(--color-green); }
  .budget-rows { display: flex; flex-direction: column; gap: .1rem; }
  .budget-row  { display: flex; justify-content: space-between; align-items: center; padding: .3rem 0; }
  .budget-label  { font-size: .85rem; color: var(--color-text-muted); }
  .budget-amount { font-size: .95rem; font-weight: 600; }
  .budget-amount.income  { color: var(--color-green); }
  .budget-amount.expense { color: var(--color-coral); }
  .budget-amount.bold    { font-weight: 800; color: var(--color-text); font-size: 1.05rem; }
  .budget-sep { height: 1px; background: var(--color-border); margin: .25rem 0; }

  /* ── Alert card ── */
  .alert-card { border-left: 3px solid var(--color-gold); }
  .alert-row  { display: flex; align-items: flex-start; gap: .6rem; padding: .4rem 0; border-top: 1px solid var(--color-border); }
  .alert-dot  { width: 8px; height: 8px; border-radius: 50%; background: var(--color-gold); margin-top: 5px; flex-shrink: 0; }
  .alert-title { font-size: .875rem; font-weight: 600; }
  .alert-sub   { font-size: .73rem; color: var(--color-text-muted); }

  /* ── Quick links ── */
  .quick-links { display: grid; grid-template-columns: 1fr 1fr; gap: .5rem; }
  .quick-btn   { text-decoration: none; justify-content: center; font-size: .83rem; }

  .muted-sm { font-size: .78rem; color: var(--color-text-muted); margin: 0; }
</style>
