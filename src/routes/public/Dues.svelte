<script>
  import { onMount } from 'svelte'
  onMount(() => { document.title = 'Pay Dues — Roxboro Elementary PTA' })
</script>

<div class="page-header">
  <div>
    <h1>Pay Your Dues</h1>
    <p class="page-subtitle">Membership funds everything the PTA does for Roxboro students and staff.</p>
  </div>
</div>

<div class="card" style="max-width: 640px">
  <h2 style="margin-bottom: var(--space-sm)">Why join?</h2>
  <p>
    PTA membership dues directly fund enrichment programs, teacher appreciation, family events,
    and the Ohio PTA's annual dues that keep our charter active. Every family who joins strengthens
    our voice at the school and district level.
  </p>
  <!-- TODO(board): replace this disabled placeholder with a real payment link
       (GiveBacks, Ohio PTA MemberHub, etc.) once one is chosen — see README. -->
  <button class="btn btn-gold btn-lg" type="button" disabled aria-disabled="true">
    Pay Dues Online
  </button>
  <p class="placeholder-note">
    Online payment is coming soon — check back, or bring cash/check to the next general meeting.
  </p>
</div>
