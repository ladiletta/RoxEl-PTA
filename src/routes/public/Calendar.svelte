<script>
  import { onMount } from 'svelte'
  import { events } from '$lib/stores.js'
  import { fetchGCalEvents } from '$lib/gcal.js'
  import { CATEGORIES, mergeEvents, upcomingEvents } from '$lib/events.js'
  import EventCard from '$lib/components/EventCard.svelte'

  let gcalEvents  = []
  let gcalLoading = false
  let filterCat   = 'All'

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
</style>
