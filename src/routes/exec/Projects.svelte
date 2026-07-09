<script>
  import { projects } from '$lib/stores.js'

  const STATUS_LIST     = ['Planning', 'Active', 'On Hold', 'Complete']
  const PRIORITY_LIST   = ['High', 'Medium', 'Low']
  const CATEGORY_LIST   = ['Fundraising', 'Events', 'Community', 'Enrichment', 'Teacher Support', 'Governance', 'Other']

  const statusBadge   = { Planning: 'badge-blue', Active: 'badge-green', 'On Hold': 'badge-gold', Complete: 'badge-gray' }
  const priorityBadge = { High: 'badge-coral', Medium: 'badge-gold', Low: 'badge-teal' }
  const catBadge      = {
    Fundraising: 'badge-green', Events: 'badge-blue', Community: 'badge-teal',
    Enrichment: 'badge-purple', 'Teacher Support': 'badge-coral', Governance: 'badge-gold', Other: 'badge-gray',
  }

  let filterStatus = 'All'
  let filterCat    = 'All'
  let query        = ''
  let showForm     = false
  let editingId    = null

  const blankProject = () => ({
    title: '', category: CATEGORY_LIST[0], status: STATUS_LIST[0],
    lead: '', dueDate: '', priority: 'Medium',
    budget: '', spent: 0, description: '', tags: '',
  })
  let form = blankProject()

  $: filtered = $projects.filter(p => {
    const matchStatus = filterStatus === 'All' || p.status === filterStatus
    const matchCat    = filterCat    === 'All' || p.category === filterCat
    const matchQ      = !query || p.title.toLowerCase().includes(query.toLowerCase())
                                || (p.description || '').toLowerCase().includes(query.toLowerCase())
    return matchStatus && matchCat && matchQ
  }).sort((a, b) => {
    const pri = { High: 0, Medium: 1, Low: 2 }
    return (pri[a.priority] ?? 1) - (pri[b.priority] ?? 1)
  })

  function saveProject() {
    const data = {
      ...form,
      budget: parseFloat(form.budget) || 0,
      spent:  parseFloat(form.spent)  || 0,
      tags: typeof form.tags === 'string' ? form.tags.split(',').map(t => t.trim()).filter(Boolean) : form.tags,
    }
    if (editingId) {
      projects.update(list => list.map(p => p.id === editingId ? { ...p, ...data } : p))
      editingId = null
    } else {
      projects.update(list => [...list, { id: Date.now(), ...data }])
    }
    form = blankProject()
    showForm = false
  }

  function startEdit(p) {
    form = { ...p, tags: Array.isArray(p.tags) ? p.tags.join(', ') : p.tags || '' }
    editingId = p.id
    showForm = true
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  function deleteProject(id) {
    if (confirm('Delete this project?')) projects.update(list => list.filter(p => p.id !== id))
  }

  function cancelForm() { form = blankProject(); editingId = null; showForm = false }

  const fmt = (n) => n > 0 ? '$' + n.toLocaleString() : '—'
  const fmtDate = (d) => d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : '—'
  const pctSpent = (p) => p.budget > 0 ? Math.min(100, Math.round(p.spent / p.budget * 100)) : 0
</script>

<div class="page-header">
  <div>
    <h1>Projects</h1>
    <p class="page-subtitle">{$projects.length} total · {$projects.filter(p=>p.status==='Active').length} active</p>
  </div>
  <button class="btn btn-primary" on:click={() => { cancelForm(); showForm = !showForm }}>
    {showForm && !editingId ? '✕ Cancel' : '+ New Project'}
  </button>
</div>

<!-- ── Form ── -->
{#if showForm}
<div class="card form-card">
  <h2 class="form-title">{editingId ? '✏️ Edit Project' : '🆕 New Project'}</h2>
  <form on:submit|preventDefault={saveProject}>
    <div class="form-grid">
      <label style="grid-column: 1/-1">
        Title
        <input bind:value={form.title} required placeholder="What are we working on?" />
      </label>
      <label>
        Category
        <select bind:value={form.category}>
          {#each CATEGORY_LIST as c}<option>{c}</option>{/each}
        </select>
      </label>
      <label>
        Status
        <select bind:value={form.status}>
          {#each STATUS_LIST as s}<option>{s}</option>{/each}
        </select>
      </label>
      <label>
        Priority
        <select bind:value={form.priority}>
          {#each PRIORITY_LIST as p}<option>{p}</option>{/each}
        </select>
      </label>
      <label>
        Lead / Owner
        <input bind:value={form.lead} placeholder="Name or 'TBD'" />
      </label>
      <label>
        Due Date
        <input type="date" bind:value={form.dueDate} />
      </label>
      <label>
        Budget ($)
        <input type="number" bind:value={form.budget} placeholder="0" min="0" />
      </label>
      <label style="grid-column: 1/-1">
        Description
        <textarea bind:value={form.description} rows="3" placeholder="What does success look like? Key notes, vendors, lessons learned…"></textarea>
      </label>
      <label style="grid-column: 1/-1">
        Tags <span style="font-weight:400;text-transform:none;font-size:.8rem">(comma-separated)</span>
        <input bind:value={form.tags} placeholder="fundraising, fall, community" />
      </label>
    </div>
    <div class="form-actions">
      <button class="btn btn-primary" type="submit">💾 Save Project</button>
      <button class="btn btn-ghost" type="button" on:click={cancelForm}>Cancel</button>
    </div>
  </form>
</div>
{/if}

<!-- ── Filters ── -->
<div class="toolbar">
  <input class="search-input" bind:value={query} placeholder="Search projects…" />
  <select bind:value={filterStatus} class="filter-select">
    <option value="All">All statuses</option>
    {#each STATUS_LIST as s}<option>{s}</option>{/each}
  </select>
  <select bind:value={filterCat} class="filter-select">
    <option value="All">All categories</option>
    {#each CATEGORY_LIST as c}<option>{c}</option>{/each}
  </select>
</div>

<!-- ── Project cards ── -->
{#if filtered.length === 0}
  <div class="empty-state">
    <div class="empty-icon">📋</div>
    <h3>No projects found</h3>
    <p>Try adjusting your filters or add a new project.</p>
  </div>
{:else}
  <div class="project-grid">
    {#each filtered as p (p.id)}
      <div class="card project-card" class:complete={p.status === 'Complete'}>
        <div class="project-header">
          <div class="project-badges">
            <span class="badge {statusBadge[p.status]}">{p.status}</span>
            <span class="badge {priorityBadge[p.priority]}">{p.priority}</span>
          </div>
          <div class="project-actions">
            <button class="btn-icon" title="Edit" on:click={() => startEdit(p)}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
            </button>
            <button class="btn-icon" title="Delete" on:click={() => deleteProject(p.id)}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14H6L5 6"/><path d="M9 6V4h6v2"/></svg>
            </button>
          </div>
        </div>

        <h3 class="project-title">{p.title}</h3>
        <span class="badge {catBadge[p.category] || 'badge-gray'}" style="margin-bottom:.5rem">{p.category}</span>

        {#if p.description}
          <p class="project-desc">{p.description}</p>
        {/if}

        <div class="project-meta-row">
          {#if p.lead}<span class="meta-item">👤 {p.lead}</span>{/if}
          {#if p.dueDate}<span class="meta-item">📅 {fmtDate(p.dueDate)}</span>{/if}
        </div>

        {#if p.budget > 0}
          <div class="budget-track">
            <div class="budget-track-labels">
              <span class="muted-sm">Budget</span>
              <span class="muted-sm">{fmt(p.spent || 0)} / {fmt(p.budget)}</span>
            </div>
            <div class="progress-bar">
              <div
                class="progress-fill"
                class:over={(p.spent||0) > p.budget}
                style="width:{pctSpent(p)}%"
              ></div>
            </div>
          </div>
        {/if}

        {#if Array.isArray(p.tags) && p.tags.length > 0}
          <div class="tag-row">
            {#each p.tags as tag}
              <span class="tag">{tag}</span>
            {/each}
          </div>
        {/if}
      </div>
    {/each}
  </div>
{/if}

<style>
  /* ── Form ── */
  .form-card { margin-bottom: 1.5rem; }
  .form-title { margin-bottom: 1rem; font-size: 1.1rem; }
  .form-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 0.75rem 1rem;
  }
  .form-actions { display: flex; gap: 0.75rem; margin-top: 1rem; }

  /* ── Filters ── */
  .filter-select {
    padding: 0.5rem 0.75rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: 0.875rem;
    background: var(--color-surface);
    color: var(--color-text);
  }

  /* ── Grid ── */
  .project-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 1rem;
  }

  /* ── Card ── */
  .project-card {
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    transition: box-shadow 0.2s, transform 0.15s;
  }
  .project-card:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }
  .project-card.complete { opacity: 0.7; }

  .project-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
  }
  .project-badges { display: flex; gap: 0.4rem; flex-wrap: wrap; }
  .project-actions { display: flex; gap: 0.25rem; }

  .project-title {
    font-size: 1rem;
    font-weight: 700;
    margin: 0.2rem 0 0.1rem;
    line-height: 1.3;
  }

  .project-desc {
    font-size: 0.82rem;
    color: var(--color-text-muted);
    line-height: 1.5;
    margin: 0;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }

  .project-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 0.25rem;
  }
  .meta-item { font-size: 0.78rem; color: var(--color-text-muted); }

  /* ── Budget progress ── */
  .budget-track { margin-top: 0.25rem; }
  .budget-track-labels { display: flex; justify-content: space-between; margin-bottom: 0.2rem; }
  .progress-bar {
    height: 5px;
    background: var(--color-border);
    border-radius: 999px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    background: var(--color-green);
    border-radius: 999px;
    transition: width 0.3s;
  }
  .progress-fill.over { background: var(--color-coral); }

  /* ── Tags ── */
  .tag-row { display: flex; flex-wrap: wrap; gap: 0.3rem; margin-top: 0.25rem; }
  .tag {
    font-size: 0.68rem;
    padding: 0.1rem 0.45rem;
    background: var(--color-bg);
    border: 1px solid var(--color-border);
    border-radius: 999px;
    color: var(--color-text-muted);
  }

  .muted-sm { font-size: 0.75rem; color: var(--color-text-muted); }
</style>
