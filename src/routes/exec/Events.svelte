<script>
  import { onMount } from 'svelte'
  import { events } from '$lib/stores.js'
  import { fetchGCalEvents } from '$lib/gcal.js'
  import { CATEGORIES, catBadge, catColor, mergeEvents, upcomingEvents, groupByMonth } from '$lib/events.js'
  import EventCard from '$lib/components/EventCard.svelte'

  const STATUS_LIST = ['Planning', 'Confirmed', 'Complete', 'Cancelled']

  let filterCat  = 'All'
  let viewMode   = 'list'   // 'list' | 'calendar'
  let showForm   = false
  let editingId  = null
  let showPast   = false

  // Google Calendar sync state
  let gcalEvents   = []
  let gcalLoading  = false
  let gcalError    = null

  onMount(async () => {
    gcalLoading = true
    try {
      gcalEvents = await fetchGCalEvents()
    } catch (err) {
      gcalError = err.message
      console.error('Google Calendar sync failed:', err)
    } finally {
      gcalLoading = false
    }
  })

  const blankEvent = () => ({
    title: '', date: '', endDate: '', category: CATEGORIES[0],
    status: 'Planning', lead: '', location: '', budget: '',
    description: '', recurring: false,
  })
  let form = blankEvent()

  $: allEvents = mergeEvents($events, gcalEvents)
  $: upcoming  = upcomingEvents(allEvents, { category: filterCat, includePast: showPast })
  $: months    = groupByMonth(allEvents)

  function saveEvent() {
    const data = { ...form, budget: parseFloat(form.budget) || 0 }
    if (editingId) {
      events.update(list => list.map(e => e.id === editingId ? { ...e, ...data } : e))
      editingId = null
    } else {
      events.update(list => [...list, { id: Date.now(), ...data }])
    }
    form = blankEvent()
    showForm = false
  }

  function startEdit(e) {
    form = { ...e }
    editingId = e.id
    showForm = true
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function deleteEvent(e) {
    if (confirm('Delete this event?')) events.update(list => list.filter(ev => ev.id !== e.id))
  }

  function cancelForm() { form = blankEvent(); editingId = null; showForm = false }
</script>

<div class="page-header">
  <div>
    <h1>Events</h1>
    <p class="page-subtitle">
      {upcoming.length} events · Annual Calendar
      {#if gcalLoading}
        <span class="gcal-status loading">⟳ Syncing Google Calendar…</span>
      {:else if gcalError}
        <span class="gcal-status error" title={gcalError}>⚠ Calendar sync failed</span>
      {:else if gcalEvents.length > 0}
        <span class="gcal-status ok">🗓 {gcalEvents.length} from Google Calendar</span>
      {/if}
    </p>
  </div>
  <div style="display:flex;gap:.5rem;align-items:center">
    <div class="view-toggle">
      <button class="toggle-btn" class:active={viewMode==='list'}     on:click={() => viewMode='list'}>☰ List</button>
      <button class="toggle-btn" class:active={viewMode==='calendar'} on:click={() => viewMode='calendar'}>📅 Monthly</button>
    </div>
    <button class="btn btn-primary" on:click={() => { cancelForm(); showForm = !showForm }}>
      {showForm && !editingId ? '✕ Cancel' : '+ Add Event'}
    </button>
  </div>
</div>

{#if showForm}
<div class="card form-card">
  <h2 class="form-title">{editingId ? '✏️ Edit Event' : '🆕 New Event'}</h2>
  <form on:submit|preventDefault={saveEvent}>
    <div class="form-grid">
      <label style="grid-column:1/-1">
        Event Title
        <input bind:value={form.title} required placeholder="What's happening?" />
      </label>
      <label>
        Start Date
        <input type="date" bind:value={form.date} required />
      </label>
      <label>
        End Date <span style="font-weight:400;text-transform:none;font-size:.8rem">(optional)</span>
        <input type="date" bind:value={form.endDate} />
      </label>
      <label>
        Category
        <select bind:value={form.category}>
          {#each CATEGORIES as c}<option>{c}</option>{/each}
        </select>
      </label>
      <label>
        Status
        <select bind:value={form.status}>
          {#each STATUS_LIST as s}<option>{s}</option>{/each}
        </select>
      </label>
      <label>
        Lead / Chair
        <input bind:value={form.lead} placeholder="Who's running it?" />
      </label>
      <label>
        Location
        <input bind:value={form.location} placeholder="School cafeteria, Gym, etc." />
      </label>
      <label>
        Budget ($)
        <input type="number" bind:value={form.budget} placeholder="0" min="0" />
      </label>
      <label style="grid-column:1/-1">
        Description
        <textarea bind:value={form.description} rows="2" placeholder="Key details, vendors, notes…"></textarea>
      </label>
      <label class="checkbox-label">
        <input type="checkbox" bind:checked={form.recurring} />
        Recurring annually
      </label>
    </div>
    <div class="form-actions">
      <button class="btn btn-primary" type="submit">💾 Save Event</button>
      <button class="btn btn-ghost" type="button" on:click={cancelForm}>Cancel</button>
    </div>
  </form>
</div>
{/if}

<!-- ── Filters ── -->
<div class="toolbar">
  <select bind:value={filterCat} class="filter-select">
    <option value="All">All categories</option>
    {#each CATEGORIES as c}<option>{c}</option>{/each}
  </select>
  <label class="checkbox-label inline">
    <input type="checkbox" bind:checked={showPast} /> Show past events
  </label>
</div>

<!-- ── LIST VIEW ── -->
{#if viewMode === 'list'}
  {#if upcoming.length === 0}
    <div class="empty-state">
      <div class="empty-icon">📅</div>
      <h3>No upcoming events</h3>
      <p>Add events using the button above, or toggle "Show past events."</p>
    </div>
  {:else}
    <div class="event-list">
      {#each upcoming as ev (ev.id)}
        <EventCard event={ev} editable showBudget onEdit={startEdit} onDelete={deleteEvent} />
      {/each}
    </div>
  {/if}
{/if}

<!-- ── MONTHLY VIEW ── -->
{#if viewMode === 'calendar'}
  <div class="monthly-view">
    {#each months as [month, evList]}
      <div class="month-group">
        <h2 class="month-header">{month}</h2>
        <div class="month-events">
          {#each evList as ev}
            <div class="month-event-row" style="border-left-color:{catColor[ev.category]||'#6B778C'}">
              <div class="month-event-day">{new Date(ev.date+'T00:00:00').getDate()}</div>
              <div class="month-event-body">
                <span class="month-event-title">{ev.title}</span>
                {#if ev.lead}<span class="month-event-meta">· {ev.lead}</span>{/if}
              </div>
              <span class="badge {catBadge[ev.category]||'badge-gray'}">{ev.category}</span>
            </div>
          {/each}
        </div>
      </div>
    {/each}
  </div>
{/if}

<style>
  .form-card  { margin-bottom: 1.5rem; }
  .form-title { margin-bottom: 1rem; font-size: 1.1rem; }
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 0.75rem 1rem;
  }
  .form-actions { display: flex; gap: .75rem; margin-top: 1rem; }

  .checkbox-label { display: flex; align-items: center; gap: .4rem; font-size: .85rem; text-transform: none; letter-spacing: 0; font-weight: 500; flex-direction: row; color: var(--color-text); }
  .checkbox-label.inline { margin-bottom: 0; }
  .checkbox-label input { width: auto; }

  .filter-select {
    padding: 0.5rem 0.75rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: 0.875rem;
    background: var(--color-surface);
    color: var(--color-text);
  }

  /* ── View toggle ── */
  .view-toggle {
    display: flex;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    overflow: hidden;
  }
  .toggle-btn {
    padding: 0.4rem 0.75rem;
    border: none;
    background: var(--color-surface);
    color: var(--color-text-muted);
    font-size: 0.8rem;
    cursor: pointer;
    font-weight: 500;
    transition: background 0.15s;
  }
  .toggle-btn.active { background: var(--color-primary); color: white; }

  /* ── List view ── */
  .event-list { display: flex; flex-direction: column; gap: .75rem; }

  /* ── Monthly view ── */
  .monthly-view { display: flex; flex-direction: column; gap: 1.5rem; }
  .month-header {
    font-size: 1rem; font-weight: 700; color: var(--color-text-muted);
    text-transform: uppercase; letter-spacing: .04em;
    margin: 0 0 .75rem; padding-bottom: .4rem;
    border-bottom: 2px solid var(--color-border);
  }
  .month-events { display: flex; flex-direction: column; gap: .4rem; }
  .month-event-row {
    display: flex; align-items: center; gap: .75rem;
    padding: .45rem .6rem;
    background: var(--color-surface); border-radius: 6px;
    border-left: 3px solid; border: 1px solid var(--color-border);
    border-left-width: 3px;
  }
  .month-event-day   { font-size: 1rem; font-weight: 800; min-width: 24px; text-align: center; }
  .month-event-body  { flex: 1; display: flex; align-items: center; gap: .4rem; flex-wrap: wrap; }
  .month-event-title { font-size: .875rem; font-weight: 600; }
  .month-event-meta  { font-size: .75rem; color: var(--color-text-muted); }

  /* ── Google Calendar sync ── */
  .gcal-status {
    display: inline-block;
    font-size: .72rem;
    font-weight: 600;
    margin-left: .6rem;
    padding: .1rem .45rem;
    border-radius: 999px;
    vertical-align: middle;
  }
  .gcal-status.loading { background: #DEEBFF; color: #0052CC; }
  .gcal-status.error   { background: #FFEBE6; color: #BF2600; cursor: default; }
  .gcal-status.ok      { background: #E3FCEF; color: #006644; }
</style>
