<script>
  import { onMount } from 'svelte'
  import { members, ptaContact } from '$lib/stores.js'
  import { currentExecutiveBoard, initials, avatarColor } from '$lib/members.js'

  onMount(() => { document.title = 'Contact / Help — Roxboro Elementary PTA' })

  $: board = currentExecutiveBoard($members)
</script>

<div class="page-header">
  <div>
    <h1>Contact / Help</h1>
    <p class="page-subtitle">Reach the board, or find out who to ask about what.</p>
  </div>
</div>

<div class="info-callout" style="margin-bottom: var(--space-xl)">
  <strong>General questions?</strong> Email
  <a href="mailto:{ptaContact.generalEmail}">{ptaContact.generalEmail}</a>
  {#if ptaContact.phone} or call {ptaContact.phone}{/if}
  — a board member will follow up.
  {#if ptaContact.meetingSchedule}<br />{ptaContact.meetingSchedule}{/if}
</div>

<div class="section-title">Executive Board</div>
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
