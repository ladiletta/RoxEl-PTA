<script>
  import { onMount } from 'svelte'
  import { documents } from '$lib/stores.js'
  import { fetchDriveFiles, mergeDriveDocuments } from '$lib/driveFiles.js'

  const CATEGORIES = ['Minutes', 'Budget & Finance', 'Forms', 'Legal & Compliance', 'Sign-Ups & Rosters', 'Governance', 'Other']
  const catBadge = {
    'Minutes':             'badge-blue',
    'Budget & Finance':    'badge-green',
    'Forms':               'badge-teal',
    'Legal & Compliance':  'badge-gold',
    'Sign-Ups & Rosters':  'badge-purple',
    'Governance':          'badge-coral',
    'Other':               'badge-gray',
  }
  const catIcon = {
    'Minutes':             '📝',
    'Budget & Finance':    '💰',
    'Forms':               '📋',
    'Legal & Compliance':  '⚖️',
    'Sign-Ups & Rosters':  '✍️',
    'Governance':          '🏛️',
    'Other':               '📄',
  }

  let query      = ''
  let filterCat  = 'All'
  let filterYear = 'All'
  let showForm   = false

  // Google Drive sync state — same pattern as gcal sync on the Events page.
  let driveFiles   = []
  let driveLoading = false
  let driveError   = null

  onMount(async () => {
    driveLoading = true
    try {
      driveFiles = await fetchDriveFiles()
    } catch (err) {
      driveError = err.message
      console.error('Google Drive sync failed:', err)
    } finally {
      driveLoading = false
    }
  })

  const blankDoc = () => ({ title: '', category: CATEGORIES[0], date: '', url: '', notes: '', year: '2025-26' })
  let form = blankDoc()

  function addDoc() {
    documents.update(list => [...list, { id: Date.now(), ...form }])
    form = blankDoc()
    showForm = false
  }

  function removeDoc(id) {
    if (confirm('Remove this document?')) documents.update(list => list.filter(d => d.id !== id))
  }

  $: allDocuments = mergeDriveDocuments($documents, driveFiles)
  $: years = ['All', ...new Set(allDocuments.map(d => d.year).filter(Boolean))]

  $: filtered = allDocuments.filter(d => {
    const matchCat  = filterCat  === 'All' || d.category === filterCat
    const matchYear = filterYear === 'All' || d.year     === filterYear
    const matchQ    = !query || d.title.toLowerCase().includes(query.toLowerCase())
                             || (d.notes || '').toLowerCase().includes(query.toLowerCase())
    return matchCat && matchYear && matchQ
  }).sort((a, b) => (b.date || '').localeCompare(a.date || ''))

  const fmtDate = (d) => d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : ''
</script>

<div class="page-header">
  <div>
    <h1>Documents</h1>
    <p class="page-subtitle">
      {allDocuments.length} files · Archive & Reference
      {#if driveLoading}
        <span class="drive-status loading">⟳ Syncing Google Drive…</span>
      {:else if driveError}
        <span class="drive-status error" title={driveError}>⚠ Drive sync failed</span>
      {:else if driveFiles.length > 0}
        <span class="drive-status ok">📁 {driveFiles.length} from Google Drive</span>
      {/if}
    </p>
  </div>
  <button class="btn btn-primary" on:click={() => showForm = !showForm}>
    {showForm ? '✕ Cancel' : '+ Add Document'}
  </button>
</div>

{#if showForm}
<div class="card form-card">
  <h2 class="form-title">📎 Add Document</h2>
  <form on:submit|preventDefault={addDoc}>
    <div class="form-grid">
      <label style="grid-column:1/-1">
        Title
        <input bind:value={form.title} required placeholder="Document name" />
      </label>
      <label>
        Category
        <select bind:value={form.category}>
          {#each CATEGORIES as c}<option>{c}</option>{/each}
        </select>
      </label>
      <label>
        Date
        <input type="date" bind:value={form.date} />
      </label>
      <label>
        Year
        <input bind:value={form.year} placeholder="2025-26" />
      </label>
      <label style="grid-column:1/-1">
        URL or File Path
        <input bind:value={form.url} placeholder="https://drive.google.com/… or archive/filename.pdf" />
      </label>
      <label style="grid-column:1/-1">
        Notes
        <textarea bind:value={form.notes} rows="2" placeholder="Short description"></textarea>
      </label>
    </div>
    <div class="form-actions">
      <button class="btn btn-primary" type="submit">💾 Save</button>
      <button class="btn btn-ghost" type="button" on:click={() => showForm = false}>Cancel</button>
    </div>
  </form>
</div>
{/if}

<!-- ── Filters ── -->
<div class="toolbar">
  <input class="search-input" bind:value={query} placeholder="Search documents…" />
  <select bind:value={filterCat} class="filter-select">
    <option value="All">All categories</option>
    {#each CATEGORIES as c}<option>{c}</option>{/each}
  </select>
  <select bind:value={filterYear} class="filter-select">
    {#each years as y}<option value={y}>{y === 'All' ? 'All years' : y}</option>{/each}
  </select>
</div>

<!-- ── Document grid ── -->
{#if filtered.length === 0}
  <div class="empty-state">
    <div class="empty-icon">📄</div>
    <h3>No documents found</h3>
    <p>Try adjusting your filters or add a new document.</p>
  </div>
{:else}
  <div class="doc-grid">
    {#each filtered as doc (doc.id)}
      <div class="card doc-card">
        <div class="doc-top">
          <span class="doc-icon">{catIcon[doc.category] || '📄'}</span>
          <div class="doc-badges">
            <span class="badge {catBadge[doc.category] || 'badge-gray'}">{doc.category}</span>
            {#if doc.year}<span class="badge badge-gray">{doc.year}</span>{/if}
            {#if doc.source === 'drive'}<span class="badge-drive" title="Synced from Google Drive">📁 Drive</span>{/if}
          </div>
          {#if doc.source === 'drive'}
            <span class="drive-readonly-hint" title="Edit this file in Google Drive">Drive ↗</span>
          {:else}
            <button class="btn-icon" title="Remove" on:click={() => removeDoc(doc.id)}>✕</button>
          {/if}
        </div>

        <h3 class="doc-title">
          {#if doc.url}
            <a href={doc.url} target="_blank" rel="noopener" class="doc-link">{doc.title}</a>
          {:else}
            {doc.title}
          {/if}
        </h3>

        {#if doc.date}
          <p class="doc-date">📅 {fmtDate(doc.date)}</p>
        {/if}

        {#if doc.notes}
          <p class="doc-notes">{doc.notes}</p>
        {/if}

        {#if doc.url}
          <a class="btn btn-ghost btn-sm doc-open" href={doc.url} target="_blank" rel="noopener">
            Open ↗
          </a>
        {/if}
      </div>
    {/each}
  </div>
{/if}

<style>
  .form-card   { margin-bottom: 1.5rem; }
  .form-title  { margin-bottom: 1rem; font-size: 1.1rem; }
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 0.75rem 1rem;
  }
  .form-actions { display: flex; gap: 0.75rem; margin-top: 1rem; }

  .filter-select {
    padding: 0.5rem 0.75rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: 0.875rem;
    background: var(--color-surface);
    color: var(--color-text);
  }

  .doc-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem;
  }

  .doc-card {
    display: flex;
    flex-direction: column;
    gap: 0.4rem;
    transition: box-shadow 0.2s, transform 0.15s;
  }
  .doc-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }

  .doc-top {
    display: flex;
    align-items: flex-start;
    gap: 0.5rem;
  }
  .doc-icon    { font-size: 1.4rem; flex-shrink: 0; }
  .doc-badges  { display: flex; flex-wrap: wrap; gap: 0.3rem; flex: 1; }

  .doc-title {
    font-size: 0.95rem;
    font-weight: 700;
    margin: 0.25rem 0 0;
    line-height: 1.3;
  }
  .doc-link {
    color: var(--color-primary-lt);
    text-decoration: none;
  }
  .doc-link:hover { text-decoration: underline; }

  .doc-date  { font-size: 0.78rem; color: var(--color-text-muted); margin: 0; }
  .doc-notes { font-size: 0.8rem; color: var(--color-text-muted); margin: 0; line-height: 1.4; }

  .doc-open { margin-top: auto; align-self: flex-start; }

  /* ── Google Drive sync — mirrors .gcal-status/.badge-gcal on Events.svelte ── */
  .drive-status {
    display: inline-block;
    font-size: .72rem;
    font-weight: 600;
    margin-left: .6rem;
    padding: .1rem .45rem;
    border-radius: 999px;
    vertical-align: middle;
  }
  .drive-status.loading { background: #DEEBFF; color: #0052CC; }
  .drive-status.error   { background: #FFEBE6; color: #BF2600; cursor: default; }
  .drive-status.ok      { background: #E3FCEF; color: #006644; }

  .badge-drive {
    background: #E3FCEF;
    color: #006644;
    font-size: .68rem;
    font-weight: 700;
    padding: .15rem .45rem;
    border-radius: 999px;
    white-space: nowrap;
  }
  .drive-readonly-hint {
    font-size: .68rem;
    color: var(--color-text-muted);
    white-space: nowrap;
    align-self: flex-start;
  }
</style>
