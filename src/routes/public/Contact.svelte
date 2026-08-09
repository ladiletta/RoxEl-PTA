<script>
  import { onMount } from 'svelte'
  import { members, ptaContact } from '$lib/stores.js'
  import { currentExecutiveBoard, initials, avatarColor } from '$lib/members.js'
  import { topicFromSearch } from '$lib/contact.js'
  import ContactForm from '$lib/components/ContactForm.svelte'

  // Other pages deep-link in with ?topic=…&about=… to preselect the subject.
  let preset = { topic: undefined, about: '' }

  onMount(() => {
    document.title = 'Contact / Help — Roxboro Elementary PTA'
    preset = topicFromSearch(window.location.search)
  })

  $: board = currentExecutiveBoard($members)
</script>

<div class="page-header">
  <div>
    <h1>Contact / Help</h1>
    <p class="page-subtitle">Reach the board, or find out who to ask about what.</p>
  </div>
</div>

{#if ptaContact.meetingSchedule || ptaContact.phone}
  <div class="info-callout" style="margin-bottom: var(--space-xl)">
    {#if ptaContact.phone}<strong>Call:</strong> {ptaContact.phone}<br />{/if}
    {ptaContact.meetingSchedule}
  </div>
{/if}

<div class="section-title">Send us a message</div>
{#key preset.topic}
  <ContactForm topic={preset.topic} about={preset.about} />
{/key}

<div class="section-title" style="margin-top: var(--space-xl)">Executive Board</div>
<div class="officer-grid">
  {#each board as m (m.id)}
    <div class="card-flat officer-card">
      <div class="avatar" style="background:{avatarColor(m)}">{initials(m)}</div>
      <div>
        <div class="officer-name">{m.firstName} {m.lastName}</div>
        <div class="officer-role">{m.role}</div>
      </div>
    </div>
  {/each}
</div>

<style>
  .officer-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: var(--space-md);
  }
  .officer-card { display: flex; align-items: center; gap: var(--space-sm); }
  .avatar {
    width: 40px; height: 40px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    color: #fff; font-weight: 700; font-size: 0.85rem;
    flex-shrink: 0;
  }
  .officer-name { font-weight: 700; font-size: 0.9rem; }
  .officer-role { font-size: 0.8rem; color: var(--color-text-muted); }
</style>
