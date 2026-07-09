<script>
  import { catBadge, catColor, fmtDate, fmtMoney, daysUntil } from '$lib/events.js'

  export let event
  export let editable = false
  export let showBudget = false
  export let onEdit = () => {}
  export let onDelete = () => {}

  $: countdown = daysUntil(event.date)
</script>

<div class="event-card card" style="border-left: 4px solid {catColor[event.category] || '#6B778C'}">
  <div class="event-card-header">
    <div class="event-date-block">
      <div class="edate-month">{new Date(event.date + 'T00:00:00').toLocaleDateString('en-US', { month: 'short' })}</div>
      <div class="edate-day">{new Date(event.date + 'T00:00:00').getDate()}</div>
    </div>
    <div class="event-card-body">
      <div class="event-card-top">
        <h3 class="event-card-title">{event.title}</h3>
        <div class="event-card-badges">
          <span class="badge {catBadge[event.category] || 'badge-gray'}">{event.category}</span>
          {#if event.recurring}<span class="badge badge-gray">↻ annual</span>{/if}
          {#if event.source === 'gcal'}<span class="badge badge-gcal" title="Synced from Google Calendar">🗓 GCal</span>{/if}
        </div>
      </div>
      <div class="event-card-meta">
        <span>{fmtDate(event.date)}{event.endDate ? ' – ' + fmtDate(event.endDate) : ''}</span>
        {#if event.lead} · <span>👤 {event.lead}</span>{/if}
        {#if event.location} · <span>📍 {event.location}</span>{/if}
        {#if showBudget && event.budget > 0} · <span>💰 {fmtMoney(event.budget)}</span>{/if}
      </div>
      {#if event.description}
        <p class="event-card-desc">{event.description}</p>
      {/if}
    </div>
    <div class="event-countdown-wrap">
      <span class="event-countdown" class:today={countdown === 'Today'} class:soon={countdown === 'Tomorrow'}>{countdown}</span>
    </div>
    {#if editable}
      <div class="event-card-actions">
        {#if event.source === 'gcal'}
          <span class="gcal-readonly-hint" title="Edit this event in Google Calendar">GCal ↗</span>
        {:else}
          <button class="btn-icon" title="Edit" on:click={() => onEdit(event)}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </button>
          <button class="btn-icon" title="Delete" on:click={() => onDelete(event)}>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6M10 11v6M14 11v6"/><path d="M9 6V4h6v2"/></svg>
          </button>
        {/if}
      </div>
    {/if}
  </div>
</div>

<style>
  .event-card { padding: 1rem 1.1rem; }
  .event-card-header { display: flex; align-items: flex-start; gap: .9rem; }

  .event-date-block {
    display: flex; flex-direction: column; align-items: center;
    min-width: 44px; background: var(--color-bg);
    border-radius: 8px; padding: .3rem .5rem;
    text-align: center;
  }
  .edate-month { font-size: .6rem; font-weight: 800; text-transform: uppercase; color: var(--brand-navy); }
  .edate-day   { font-size: 1.3rem; font-weight: 900; line-height: 1.1; color: var(--color-text); }

  .event-card-body   { flex: 1; min-width: 0; }
  .event-card-top    { display: flex; align-items: flex-start; gap: .5rem; flex-wrap: wrap; }
  .event-card-title  { font-size: .95rem; font-weight: 700; margin: 0; }
  .event-card-badges { display: flex; gap: .3rem; flex-wrap: wrap; }
  .event-card-meta   { font-size: .75rem; color: var(--color-text-muted); margin: .2rem 0; }
  .event-card-desc   { font-size: .8rem; color: var(--color-text-muted); margin: .25rem 0 0; line-height: 1.4; }

  .event-countdown-wrap { align-self: center; flex-shrink: 0; }
  .event-countdown {
    display: inline-block;
    font-size: .7rem; font-weight: 700;
    padding: .2rem .55rem;
    border-radius: 999px;
    background: #DEEBFF; color: var(--brand-navy);
    white-space: nowrap;
  }
  .event-countdown.today { background: #E3FCEF; color: #006644; }
  .event-countdown.soon  { background: #FFFAE6; color: #974F0C; }
  .event-card-actions { display: flex; gap: .15rem; align-self: flex-start; }

  .badge-gcal {
    background: #EAE6FF;
    color: #403294;
    font-size: .68rem;
    font-weight: 700;
    padding: .15rem .45rem;
    border-radius: 999px;
    white-space: nowrap;
  }

  .gcal-readonly-hint {
    font-size: .68rem;
    color: var(--color-text-muted);
    white-space: nowrap;
    opacity: 0.7;
    padding: .2rem .3rem;
  }
</style>
