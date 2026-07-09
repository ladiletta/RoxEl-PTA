<script>
  import { onMount } from 'svelte'
  import { Link } from 'svelte-routing'
  import { events } from '$lib/stores.js'
  import { fetchGCalEvents } from '$lib/gcal.js'
  import { mergeEvents, upcomingEvents } from '$lib/events.js'
  import EventCard from '$lib/components/EventCard.svelte'

  let gcalEvents = []

  onMount(() => {
    document.title = 'Roxboro Elementary PTA — Cleveland Heights, OH'
    fetchGCalEvents().then(evs => (gcalEvents = evs)).catch(() => {})
  })

  $: nextEvent = upcomingEvents(mergeEvents($events, gcalEvents))[0]

  const ctas = [
    { href: '/calendar',  icon: '📅', title: 'Calendar',       desc: 'See every upcoming event, meeting, and fundraiser.' },
    { href: '/volunteer', icon: '🙋', title: 'Volunteer',      desc: 'Find an open role or sign up to help at an event.' },
    { href: '/dues',      icon: '💳', title: 'Pay Dues',       desc: 'Join or renew your PTA membership.' },
    { href: '/contact',   icon: '✉️', title: 'Contact / Help', desc: 'Reach the board or get help with anything PTA.' },
  ]
</script>

<section class="hero">
  <h1>Roxboro Elementary PTA</h1>
  <p>
    We're the parent-teacher association behind Roxboro's fundraisers, enrichment programs,
    teacher support, and community events — every Tiger, every family, all year long.
  </p>
  <Link class="btn btn-gold btn-lg" to="/volunteer">Get Involved</Link>
  <Link class="btn btn-black btn-lg" to="/calendar">View Calendar</Link>
</section>

{#if nextEvent}
  <div class="section-title">Next Up</div>
  <div style="margin-bottom: var(--space-xl)">
    <EventCard event={nextEvent} />
  </div>
{/if}

<div class="section-title">Get Started</div>
<div class="cta-grid">
  {#each ctas as c}
    <a class="cta-tile" href={c.href} data-native>
      <span class="cta-icon" aria-hidden="true">{c.icon}</span>
      <h3>{c.title}</h3>
      <p>{c.desc}</p>
    </a>
  {/each}
</div>

<p class="placeholder-note">
  Roxboro Elementary School PTA is a 501(c)(3) nonprofit, Cleveland Heights-University Heights City School District.
</p>
