<script>
  import { members, committees } from '$lib/stores.js'
  import { displayGroup, initials, avatarColor } from '$lib/members.js'

  // Role suggestions for datalist — free-text input, so any value is valid
  const ROLE_SUGGESTIONS = [
    'President', 'Vice President', 'Treasurer',
    'Communications Secretary', 'Recording Secretary',
    'PTA Council Delegate', 'Past President',
    'Committee Chair', 'Committee Co-Chair', 'Committee Member',
    'Garden Club Lead', 'Diversity Committee Lead',
    'Multicultural Night Chair', 'Book Fair Chair', 'Volunteer',
  ]
  const SCHOOL_YEARS = [
    '2021-22','2022-23','2023-24','2024-25',
    '2025-26','2026-27','2027-28','2028-29',
  ]
  // Fixed display groups — order matters
  const GROUP_ORDER  = ['Executive Board', 'Committee', 'Alumni']
  const GROUP_LABELS = {
    'Executive Board': 'Executive Board',
    'Committee':       'Committees & Volunteers',
    'Alumni':          'Alumni',
  }

  // ── UI state ──
  let query                = ''
  let showForm             = false
  let editingId            = null
  let showCommitteeManager = false
  let editingCommitteeId   = null
  let editingCommitteeName = ''
  let newCommitteeName     = ''

  // ── Member form ──
  const blankMember = () => ({
    firstName: '', lastName: '', role: '',
    committee: 'Executive Board', email: '', phone: '',
    termYear: 0, notes: '',
    serviceHistory: [],
  })
  let form = blankMember()

  $: filtered = $members.filter(m => {
    if (!query) return true
    const q = query.toLowerCase()
    return (
      `${m.firstName} ${m.lastName}`.toLowerCase().includes(q) ||
      (m.role      || '').toLowerCase().includes(q) ||
      (m.committee || '').toLowerCase().includes(q)
    )
  })

  $: grouped = (() => {
    const g = { 'Executive Board': [], 'Committee': [], 'Alumni': [] }
    filtered.forEach(m => g[displayGroup(m)].push(m))
    return g
  })()

  // ── Member CRUD ──
  function saveMember() {
    if (editingId) {
      members.update(list => list.map(m => m.id === editingId ? { ...m, ...form } : m))
      editingId = null
    } else {
      members.update(list => [...list, { id: Date.now(), ...form }])
    }
    form = blankMember()
    showForm = false
  }
  function startEdit(m) {
    form = { ...m, serviceHistory: (m.serviceHistory || []).map(e => ({ ...e })) }
    editingId = m.id
    showForm   = true
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
  function deleteMember(id) {
    if (confirm('Remove this member?')) members.update(list => list.filter(m => m.id !== id))
  }
  function cancelForm() { form = blankMember(); editingId = null; showForm = false }

  // ── Service history ──
  function addServiceEntry() {
    form.serviceHistory = [...form.serviceHistory, { year: '2026-27', role: form.role || '', current: true }]
  }
  function removeServiceEntry(i) {
    form.serviceHistory = form.serviceHistory.filter((_, j) => j !== i)
  }
  const sortedHistory = (m) =>
    [...(m.serviceHistory || [])].sort((a, b) => a.year.localeCompare(b.year))

  // ── Committee management ──
  function addCommittee() {
    const name = newCommitteeName.trim()
    if (!name) return
    committees.update(list => [...list, { id: Date.now(), name, active: true }])
    newCommitteeName = ''
  }
  function startRenameCommittee(c) {
    editingCommitteeId   = c.id
    editingCommitteeName = c.name
  }
  function saveCommitteeName(id) {
    const name = editingCommitteeName.trim()
    if (name) committees.update(list => list.map(c => c.id === id ? { ...c, name } : c))
    editingCommitteeId = null
  }
  function archiveCommittee(id) {
    committees.update(list => list.map(c => c.id === id ? { ...c, active: false } : c))
  }
  function restoreCommittee(id) {
    committees.update(list => list.map(c => c.id === id ? { ...c, active: true } : c))
  }

  // ── Display helpers ──
  const boardRoles   = ['President','Vice President','Treasurer','Communications Secretary','Recording Secretary','PTA Council Delegate']
</script>

<!-- ── Page header ── -->
<div class="page-header">
  <div>
    <h1>Members</h1>
    <p class="page-subtitle">
      {$members.length} people ·
      {grouped['Executive Board'].length} board ·
      {grouped['Committee'].length} committee ·
      {grouped['Alumni'].length} alumni
    </p>
  </div>
  <div style="display:flex;gap:.5rem;align-items:center">
    <button class="btn btn-ghost" class:btn-active={showCommitteeManager}
      on:click={() => showCommitteeManager = !showCommitteeManager}>
      ⚙ Committees
    </button>
    <button class="btn btn-primary" on:click={() => { cancelForm(); showForm = !showForm }}>
      {showForm && !editingId ? '✕ Cancel' : '+ Add Member'}
    </button>
  </div>
</div>

<!-- ── Committee Manager ── -->
{#if showCommitteeManager}
<div class="card committee-mgr">
  <div class="cmgr-header">
    <span class="cmgr-title">Manage Committees</span>
    <button class="btn-icon" title="Close"
      on:click={() => showCommitteeManager = false}>
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="14" height="14">
        <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    </button>
  </div>

  <div class="cmgr-list">
    {#each $committees as c (c.id)}
      <div class="cmgr-row" class:cmgr-archived={!c.active}>
        {#if editingCommitteeId === c.id}
          <input class="cmgr-input" bind:value={editingCommitteeName}
            on:keydown={e => e.key === 'Enter' && saveCommitteeName(c.id)} />
          <button class="btn btn-primary btn-sm" on:click={() => saveCommitteeName(c.id)}>Save</button>
          <button class="btn btn-ghost btn-sm" on:click={() => editingCommitteeId = null}>Cancel</button>
        {:else}
          <span class="cmgr-name">{c.name}{!c.active ? ' — archived' : ''}</span>
          <div class="cmgr-row-actions">
            <button class="btn-icon" title="Rename" on:click={() => startRenameCommittee(c)}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
                <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/>
                <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
              </svg>
            </button>
            {#if c.active}
              <button class="btn-icon" title="Archive (hide from dropdowns)" on:click={() => archiveCommittee(c.id)}>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
                  <polyline points="21 8 21 21 3 21 3 8"/>
                  <rect x="1" y="3" width="22" height="5"/>
                  <line x1="10" y1="12" x2="14" y2="12"/>
                </svg>
              </button>
            {:else}
              <button class="btn-icon" title="Restore" on:click={() => restoreCommittee(c.id)}>
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
                  <polyline points="1 4 1 10 7 10"/>
                  <path d="M3.51 15a9 9 0 102.13-9.36L1 10"/>
                </svg>
              </button>
            {/if}
          </div>
        {/if}
      </div>
    {/each}
  </div>

  <div class="cmgr-add">
    <input class="cmgr-input cmgr-input-new" bind:value={newCommitteeName}
      placeholder="New committee name…"
      on:keydown={e => e.key === 'Enter' && addCommittee()} />
    <button class="btn btn-primary btn-sm" on:click={addCommittee}>+ Add</button>
  </div>
</div>
{/if}

<!-- ── Add / Edit form ── -->
{#if showForm}
<div class="card form-card">
  <h2 class="form-title">{editingId ? '✏️ Edit Member' : '🆕 Add Member'}</h2>
  <form on:submit|preventDefault={saveMember}>
    <div class="form-grid">

      <label>
        First Name
        <input bind:value={form.firstName} required placeholder="First" />
      </label>
      <label>
        Last Name
        <input bind:value={form.lastName} required placeholder="Last" />
      </label>

      <!-- Free-text role with suggestions — no longer a constrained <select> -->
      <label>
        Role / Title
        <input list="role-list" bind:value={form.role}
          placeholder="e.g. President, Garden Club Lead…" />
        <datalist id="role-list">
          {#each ROLE_SUGGESTIONS as r}<option value={r} />{/each}
        </datalist>
      </label>

      <!-- Committee from managed list, still free-text so archived names don't break edits -->
      <label>
        Committee
        <input list="committee-list" bind:value={form.committee}
          placeholder="Select or type…" />
        <datalist id="committee-list">
          {#each $committees.filter(c => c.active) as c}<option value={c.name} />{/each}
          <option value="Alumni" />
        </datalist>
      </label>

      <label>
        Email
        <input type="email" bind:value={form.email} placeholder="email@example.com" />
      </label>
      <label>
        Phone
        <input bind:value={form.phone} placeholder="(216) 555-0123" />
      </label>
      <label>
        Term Year
        <span style="font-size:.75rem;text-transform:none;font-weight:400">(1–3 board; 0 others)</span>
        <input type="number" bind:value={form.termYear} min="0" max="3" />
      </label>
      <label style="grid-column:1/-1">
        Notes
        <textarea bind:value={form.notes} rows="2"
          placeholder="Role notes, strengths, transition info…"></textarea>
      </label>

      <!-- ── Years of Service ── -->
      <div class="svc-editor" style="grid-column:1/-1">
        <div class="svc-editor-header">
          <span class="svc-editor-title">Years of Service</span>
          <button type="button" class="btn btn-ghost btn-sm" on:click={addServiceEntry}>+ Add year</button>
        </div>
        {#if form.serviceHistory.length === 0}
          <p class="svc-hint">No history yet — use "+ Add year" to record each school year served.</p>
        {:else}
          <div class="svc-rows">
            {#each form.serviceHistory as entry, i}
              <div class="svc-row">
                <select bind:value={entry.year} class="svc-select svc-year-sel">
                  {#each SCHOOL_YEARS as y}<option>{y}</option>{/each}
                </select>
                <!-- Free-text role in service history too -->
                <input list="svc-role-list" bind:value={entry.role}
                  class="svc-input svc-role-sel" placeholder="Role…" />
                <datalist id="svc-role-list">
                  {#each ROLE_SUGGESTIONS as r}<option value={r} />{/each}
                </datalist>
                <label class="svc-current-label">
                  <input type="checkbox" bind:checked={entry.current} />
                  Current
                </label>
                <button type="button" class="btn-icon" title="Remove"
                  on:click={() => removeServiceEntry(i)}>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" width="12" height="12">
                    <line x1="18" y1="6" x2="6" y2="18"/>
                    <line x1="6" y1="6" x2="18" y2="18"/>
                  </svg>
                </button>
              </div>
            {/each}
          </div>
        {/if}
      </div>

    </div>
    <div class="form-actions">
      <button class="btn btn-primary" type="submit">💾 Save</button>
      <button class="btn btn-ghost" type="button" on:click={cancelForm}>Cancel</button>
    </div>
  </form>
</div>
{/if}

<!-- ── Search ── -->
<div class="toolbar">
  <input class="search-input" bind:value={query} placeholder="Search name, role, or committee…" />
</div>

<!-- ── Three fixed groups ── -->
{#each GROUP_ORDER as group}
  {#if grouped[group] && grouped[group].length > 0}
    <div class="committee-section">
      <h2 class="committee-header">
        {GROUP_LABELS[group]}
        <span class="group-count">{grouped[group].length}</span>
      </h2>
      <div class="member-grid">
        {#each grouped[group] as m (m.id)}
          <div class="card member-card">
            <div class="member-top">
              <div class="avatar" style="background:{avatarColor(m)}">
                {initials(m)}
              </div>
              <div class="member-info">
                <div class="member-name">{m.firstName} {m.lastName}</div>
                <div class="member-role">
                  {m.role || '—'}
                  {#if group === 'Committee' && m.committee}
                    <span class="member-committee-tag">· {m.committee}</span>
                  {/if}
                </div>
              </div>
              <div class="member-actions">
                <button class="btn-icon" title="Edit" on:click={() => startEdit(m)}>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
                    <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/>
                    <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/>
                  </svg>
                </button>
                <button class="btn-icon" title="Remove" on:click={() => deleteMember(m.id)}>
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
                    <polyline points="3 6 5 6 21 6"/>
                    <path d="M19 6l-1 14H6L5 6"/>
                    <path d="M9 6V4h6v2"/>
                  </svg>
                </button>
              </div>
            </div>

            {#if boardRoles.includes(m.role) && m.termYear}
              <div class="term-track">
                <span class="term-label">Term year {m.termYear}/3</span>
                <div class="term-pips">
                  {#each [1,2,3] as y}
                    <div class="pip" class:filled={y <= m.termYear}></div>
                  {/each}
                </div>
              </div>
            {/if}

            {#if m.serviceHistory && m.serviceHistory.length > 0}
              <div class="svc-history">
                {#each sortedHistory(m) as entry}
                  <div class="svc-chip" class:svc-chip-current={entry.current}>
                    <span class="svc-chip-year">{entry.year}</span>
                    <span class="svc-chip-role">{entry.role}</span>
                    {#if entry.current}<span class="svc-chip-dot" title="Current role">●</span>{/if}
                  </div>
                {/each}
              </div>
            {/if}

            {#if m.email}
              <a class="member-contact" href="mailto:{m.email}">{m.email}</a>
            {/if}
            {#if m.phone}
              <a class="member-contact" href="tel:{m.phone.replace(/\D/g,'')}">{m.phone}</a>
            {/if}
            {#if m.notes}
              <p class="member-notes">{m.notes}</p>
            {/if}
          </div>
        {/each}
      </div>
    </div>
  {/if}
{/each}

{#if filtered.length === 0}
  <div class="empty-state">
    <div class="empty-icon">👥</div>
    <h3>No members found</h3>
    <p>Add board members, committee chairs, and key volunteers here.</p>
  </div>
{/if}

<style>
  /* ── Form ── */
  .form-card  { margin-bottom: 1.5rem; }
  .form-title { margin-bottom: 1rem; font-size: 1.1rem; }
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: .75rem 1rem;
  }
  .form-actions { display: flex; gap: .75rem; margin-top: 1rem; }

  .btn-active { background: var(--color-bg); border-color: var(--color-primary); }

  /* ── Committee Manager ── */
  .committee-mgr {
    margin-bottom: 1.5rem;
    padding: 1rem 1.1rem;
  }
  .cmgr-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: .75rem;
  }
  .cmgr-title {
    font-size: .85rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .06em;
    color: var(--color-text-muted);
  }
  .cmgr-list {
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin-bottom: .75rem;
  }
  .cmgr-row {
    display: flex;
    align-items: center;
    gap: .5rem;
    padding: .3rem .4rem;
    border-radius: 6px;
    background: var(--color-bg);
  }
  .cmgr-archived { opacity: .5; }
  .cmgr-name {
    flex: 1;
    font-size: .875rem;
    font-weight: 500;
  }
  .cmgr-row-actions { display: flex; gap: .15rem; margin-left: auto; }
  .cmgr-input {
    flex: 1;
    padding: .28rem .55rem;
    border: 1.5px solid var(--color-primary);
    border-radius: var(--radius);
    font-size: .875rem;
    background: var(--color-surface);
    color: var(--color-text);
    outline: none;
  }
  .cmgr-add {
    display: flex;
    gap: .5rem;
    align-items: center;
    padding-top: .6rem;
    border-top: 1px solid var(--color-border);
  }
  .cmgr-input-new { background: var(--color-surface); border-color: var(--color-border); }
  .btn-sm { font-size: .75rem; padding: .22rem .6rem; }

  /* ── Group headers ── */
  .committee-section { margin-bottom: 2rem; }
  .committee-header {
    display: flex;
    align-items: center;
    gap: .5rem;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: var(--color-text-muted);
    margin-bottom: .75rem;
    padding-bottom: .4rem;
    border-bottom: 2px solid var(--color-border);
  }
  .group-count {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 18px;
    height: 18px;
    padding: 0 5px;
    background: var(--color-border);
    border-radius: 999px;
    font-size: .65rem;
    font-weight: 700;
    color: var(--color-text-muted);
    letter-spacing: 0;
    text-transform: none;
  }

  /* ── Member grid & cards ── */
  .member-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 1rem;
  }
  .member-card { transition: box-shadow .2s, transform .15s; }
  .member-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

  .member-top {
    display: flex;
    align-items: flex-start;
    gap: .75rem;
    margin-bottom: .6rem;
  }
  .avatar {
    width: 44px; height: 44px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: .95rem; font-weight: 800; color: white;
    flex-shrink: 0; letter-spacing: .02em;
  }
  .member-info { flex: 1; min-width: 0; }
  .member-name { font-size: .95rem; font-weight: 700; line-height: 1.2; }
  .member-role { font-size: .78rem; color: var(--color-text-muted); margin-top: .15rem; }
  .member-committee-tag { opacity: .75; }
  .member-actions { display: flex; gap: .2rem; }

  .term-track { display: flex; align-items: center; gap: .5rem; margin-bottom: .4rem; }
  .term-label  { font-size: .72rem; color: var(--color-text-muted); }
  .term-pips   { display: flex; gap: 3px; }
  .pip { width: 8px; height: 8px; border-radius: 50%; background: var(--color-border); }
  .pip.filled { background: var(--color-primary); }

  .member-contact {
    display: block;
    font-size: .78rem;
    color: var(--color-primary-lt);
    text-decoration: none;
    margin-bottom: .2rem;
    word-break: break-all;
  }
  .member-contact:hover { text-decoration: underline; }

  .member-notes {
    font-size: .78rem;
    color: var(--color-text-muted);
    line-height: 1.4;
    margin: .35rem 0 0;
    border-top: 1px solid var(--color-border);
    padding-top: .4rem;
  }

  /* ── Service history — card timeline ── */
  .svc-history {
    display: flex; flex-direction: column; gap: 2px;
    margin: .35rem 0; padding: .35rem 0;
    border-top: 1px solid var(--color-border);
  }
  .svc-chip {
    display: flex; align-items: center; gap: .35rem;
    font-size: .72rem; color: var(--color-text-muted); padding: .1rem 0;
  }
  .svc-chip-current { color: var(--color-text); font-weight: 600; }
  .svc-chip-year {
    font-variant-numeric: tabular-nums;
    min-width: 4.5rem; opacity: .75;
  }
  .svc-chip-current .svc-chip-year { opacity: 1; }
  .svc-chip-role { flex: 1; }
  .svc-chip-dot  { color: var(--color-primary); font-size: .55rem; line-height: 1; }

  /* ── Service history — form editor ── */
  .svc-editor {
    background: var(--color-bg);
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    padding: .65rem .8rem .7rem;
  }
  .svc-editor-header {
    display: flex; align-items: center;
    justify-content: space-between; margin-bottom: .5rem;
  }
  .svc-editor-title {
    font-size: .78rem; font-weight: 700;
    text-transform: uppercase; letter-spacing: .05em;
    color: var(--color-text-muted);
  }
  .svc-hint { font-size: .78rem; color: var(--color-text-muted); margin: 0; font-style: italic; }
  .svc-rows { display: flex; flex-direction: column; gap: .4rem; }
  .svc-row  { display: flex; align-items: center; gap: .5rem; flex-wrap: wrap; }
  .svc-select, .svc-input {
    padding: .28rem .5rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: .8rem;
    background: var(--color-surface);
    color: var(--color-text);
  }
  .svc-year-sel { width: 7rem; }
  .svc-role-sel { flex: 1; min-width: 10rem; }
  .svc-current-label {
    display: flex; align-items: center; gap: .3rem;
    font-size: .78rem; color: var(--color-text-muted);
    white-space: nowrap; cursor: pointer;
  }
  .svc-current-label input { width: auto; margin: 0; }
</style>
