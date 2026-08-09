<script>
  import { onMount } from 'svelte'
  import { events } from '$lib/stores.js'
  import { fetchGCalEvents } from '$lib/gcal.js'
  import { CATEGORIES, mergeEvents, upcomingEvents } from '$lib/events.js'
  import { subscribeLinks } from '$lib/subscribe.js'
  import EventCard from '$lib/components/EventCard.svelte'

  let gcalEvents  = []
  let gcalLoading = false
  let filterCat   = 'All'

  // Null when no calendar is configured — the whole block hides rather than
  // offering links that go nowhere.
  const links = subscribeLinks()

  let copied = false
  let copyTimer

  async function copyFeed() {
    try {
      await navigator.clipboard.writeText(links.ics)
      copied = true
      clearTimeout(copyTimer)
      copyTimer = setTimeout(() => (copied = false), 2000)
    } catch {
      // Clipboard access can be denied (insecure context, or the user said no).
      // The other two buttons still work, so fail quietly rather than alarm.
    }
  }

  onMount(async () => {
    document.title = 'Calendar — Roxboro Elementary PTA'
    gcalLoading = true
    try {
      gcalEvents = await fetchGCalEvents()
    } finally {
      gcalLoading = false
    }
  })

  $: upcoming = upcomingEvents(mergeEvents($events, gcalEvents), { category: filterCat })
</script>

<div class="page-header">
  <div>
    <h1>Calendar</h1>
    <p class="page-subtitle">Every upcoming PTA event, meeting, and fundraiser{gcalLoading ? ' · syncing…' : ''}</p>
  </div>
</div>

<div class="toolbar">
  <select bind:value={filterCat} class="filter-select">
    <option value="All">All categories</option>
    {#each CATEGORIES as c}<option>{c}</option>{/each}
  </select>
</div>

{#if upcoming.length === 0}
  <div class="empty-state">
    <div class="empty-icon">📅</div>
    <h3>No upcoming events right now</h3>
    <p>Check back soon, or try a different category.</p>
  </div>
{:else}
  <div class="event-list">
    {#each upcoming as ev (ev.id)}
      <EventCard event={ev} />
    {/each}
  </div>
{/if}

{#if links}
  <div class="card subscribe">
    <div class="subscribe-copy">
      <h2 class="section-title">Never miss an event</h2>
      <p>
        Subscribe once and every PTA event lands in your own calendar —
        including the ones we add later.
      </p>
    </div>
    <div class="subscribe-actions">
      <a class="btn btn-teal" href={links.webcal}>Apple / Outlook</a>
      <a class="btn btn-ghost" href={links.google} target="_blank" rel="noopener">Google Calendar</a>
      <button class="btn btn-ghost" on:click={copyFeed}>
        {copied ? 'Copied ✓' : 'Copy feed link'}
      </button>
    </div>
  </div>
{/if}

<style>
  .filter-select {
    padding: 0.5rem 0.75rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: 0.875rem;
    background: var(--color-surface);
    color: var(--color-text);
  }
  .event-list { display: flex; flex-direction: column; gap: .75rem; }

  .subscribe {
    margin-top: var(--space-lg);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: var(--space-md);
  }
  .subscribe-copy { min-width: 0; }
  .subscribe-copy .section-title { margin-bottom: 0.25rem; }
  .subscribe-copy p {
    margin: 0;
    font-size: 0.875rem;
    color: var(--color-text-muted);
    max-width: 42ch;
  }
  /* Wraps to a stacked row on a phone rather than overflowing the card. */
  .subscribe-actions { display: flex; flex-wrap: wrap; gap: var(--space-sm); }
</style>
