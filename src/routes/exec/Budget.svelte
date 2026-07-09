<script>
  import { budgetLines } from '$lib/stores.js'

  let filterType = 'All'   // 'All' | 'income' | 'expense'
  let filterCat  = 'All'

  $: categories = ['All', ...new Set($budgetLines.map(l => l.category))]

  $: filtered = $budgetLines.filter(l => {
    const matchType = filterType === 'All' || l.type === filterType
    const matchCat  = filterCat  === 'All' || l.category === filterCat
    return matchType && matchCat
  })

  $: income  = $budgetLines.filter(l => l.type === 'income')
  $: expense = $budgetLines.filter(l => l.type === 'expense')

  $: totalBudgetedIncome  = income.reduce((s, l) => s + (l.budgeted || 0), 0)
  $: totalActualIncome    = income.reduce((s, l) => s + (l.actual   || 0), 0)
  $: totalBudgetedExpense = expense.reduce((s, l) => s + (l.budgeted || 0), 0)
  $: totalActualExpense   = expense.reduce((s, l) => s + (l.actual   || 0), 0)
  $: netBudgeted          = totalBudgetedIncome - totalBudgetedExpense
  $: netActual            = totalActualIncome   - totalActualExpense

  // By category (expense)
  $: expenseByCategory = expense.reduce((acc, l) => {
    if (!acc[l.category]) acc[l.category] = { budgeted: 0, actual: 0 }
    acc[l.category].budgeted += l.budgeted || 0
    acc[l.category].actual   += l.actual   || 0
    return acc
  }, {})

  const fmt = (n) => '$' + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
  const variance = (budgeted, actual) => budgeted - actual

  const catColor = {
    'Enrichment':       '#6554C0',
    'Programs':         '#0052CC',
    'Teacher & Staff':  '#FF5630',
    'General':          '#6B778C',
    'Fundraising':      '#36B37E',
    'Gifts':            '#FF991F',
    'Donations':        '#00B8D9',
    'Programs':         '#0052CC',
    'Membership':       '#6554C0',
    'Merchandise':      '#FF991F',
  }

  // Simple bar chart percentages
  const maxCatActual = (cats) => Math.max(...Object.values(cats).map(v => v.actual), 1)
</script>

<div class="page-header">
  <div>
    <h1>Budget</h1>
    <p class="page-subtitle">2025–26 · Budget vs. Actuals</p>
  </div>
  <span class="badge badge-gold">Data through March 2026</span>
</div>

<!-- ── Top summary cards ── -->
<div class="summary-grid">
  <div class="card summary-card income-card">
    <div class="summary-label">💰 Total Income</div>
    <div class="summary-row">
      <div>
        <div class="summary-sub">Budgeted</div>
        <div class="summary-val">{fmt(totalBudgetedIncome)}</div>
      </div>
      <div class="summary-arrow">→</div>
      <div>
        <div class="summary-sub">Actual</div>
        <div class="summary-val green">{fmt(totalActualIncome)}</div>
      </div>
      <div class="summary-diff" class:positive={totalActualIncome >= totalBudgetedIncome}>
        {totalActualIncome >= totalBudgetedIncome ? '▲' : '▼'}
        {fmt(Math.abs(totalActualIncome - totalBudgetedIncome))}
      </div>
    </div>
  </div>

  <div class="card summary-card expense-card">
    <div class="summary-label">📤 Total Expenses</div>
    <div class="summary-row">
      <div>
        <div class="summary-sub">Budgeted</div>
        <div class="summary-val">{fmt(totalBudgetedExpense)}</div>
      </div>
      <div class="summary-arrow">→</div>
      <div>
        <div class="summary-sub">Actual</div>
        <div class="summary-val coral">{fmt(totalActualExpense)}</div>
      </div>
      <div class="summary-diff" class:positive={totalActualExpense <= totalBudgetedExpense}>
        {totalActualExpense <= totalBudgetedExpense ? '▼' : '▲'}
        {fmt(Math.abs(totalActualExpense - totalBudgetedExpense))}
        {totalActualExpense <= totalBudgetedExpense ? 'under' : 'over'}
      </div>
    </div>
  </div>

  <div class="card summary-card net-card">
    <div class="summary-label">🏦 Net / Bank Balance</div>
    <div class="summary-row">
      <div>
        <div class="summary-sub">Net YTD</div>
        <div class="summary-val" class:green={netActual >= 0} class:coral={netActual < 0}>{fmt(netActual)}</div>
      </div>
      <div class="summary-sep"></div>
      <div>
        <div class="summary-sub">Bank Balance</div>
        <div class="summary-val bold">$24,816</div>
      </div>
    </div>
    <p class="summary-note">As of March 2026 · Includes prior-year carry-forward</p>
  </div>
</div>

<!-- ── Expense by category chart ── -->
<div class="card" style="margin:1.25rem 0">
  <div class="section-title" style="margin-bottom:1rem">📊 Expenses by Category</div>
  {#each Object.entries(expenseByCategory) as [cat, vals]}
    {@const pct = Math.round(vals.actual / Math.max(totalActualExpense, 1) * 100)}
    {@const barPct = Math.min(100, Math.round(vals.actual / Math.max(...Object.values(expenseByCategory).map(v=>v.actual), 1) * 100))}
    <div class="cat-row">
      <div class="cat-name">{cat}</div>
      <div class="cat-bar-wrap">
        <div class="cat-bar" style="width:{barPct}%; background:{catColor[cat] || '#6554C0'}"></div>
      </div>
      <div class="cat-vals">
        <span class="cat-actual">{fmt(vals.actual)}</span>
        <span class="cat-of">/</span>
        <span class="cat-budget">{fmt(vals.budgeted)}</span>
        <span class="cat-pct">({pct}%)</span>
      </div>
    </div>
  {/each}
</div>

<!-- ── Line-item table ── -->
<div class="card">
  <div class="table-header">
    <div class="section-title">📋 Line Items</div>
    <div class="table-filters">
      <select bind:value={filterType} class="filter-select">
        <option value="All">Income + Expenses</option>
        <option value="income">Income only</option>
        <option value="expense">Expenses only</option>
      </select>
      <select bind:value={filterCat} class="filter-select">
        {#each categories as c}<option value={c}>{c === 'All' ? 'All categories' : c}</option>{/each}
      </select>
    </div>
  </div>

  <div class="budget-table">
    <div class="bt-head">
      <span>Category</span>
      <span>Item</span>
      <span class="right">Budgeted</span>
      <span class="right">Actual</span>
      <span class="right">Variance</span>
    </div>
    {#each filtered as line}
      {@const v = variance(line.budgeted, line.actual)}
      {@const isIncome = line.type === 'income'}
      {@const isOver = line.actual > line.budgeted}
      {@const good   = isIncome ? isOver : !isOver}
      {@const arrow  = isOver ? '▲' : '▼'}
      <div class="bt-row" class:income-row={isIncome}>
        <span class="bt-cat">
          <span class="cat-dot" style="background:{catColor[line.category] || '#6B778C'}"></span>
          {line.category}
        </span>
        <span class="bt-item">{line.item}</span>
        <span class="right">{fmt(line.budgeted)}</span>
        <span class="right bold">{fmt(line.actual)}</span>
        <span class="right variance" class:good class:bad={!good}>
          {arrow} {fmt(Math.abs(line.actual - line.budgeted))}
        </span>
      </div>
    {:else}
      <div class="bt-empty">No line items match filter.</div>
    {/each}

    <!-- Totals -->
    <div class="bt-total">
      <span style="grid-column:1/3">
        {filterType === 'income' ? 'Total Income' : filterType === 'expense' ? 'Total Expenses' : 'Net'}
      </span>
      <span class="right">
        {filterType === 'income'  ? fmt(totalBudgetedIncome)  :
         filterType === 'expense' ? fmt(totalBudgetedExpense) :
         fmt(Math.abs(netBudgeted))}
      </span>
      <span class="right bold">
        {filterType === 'income'  ? fmt(totalActualIncome)  :
         filterType === 'expense' ? fmt(totalActualExpense) :
         fmt(Math.abs(netActual))}
      </span>
      <span class="right"></span>
    </div>
  </div>
</div>

<div class="footnote">
  Source: Roxboro Elementary PTA Quicken / GiveBacks export · Data through March 9, 2026.
  To update: export from Quicken and run <code>python tools/budget_report.py</code>.
</div>

<style>
  /* ── Summary cards ── */
  .summary-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1rem;
    margin-bottom: 0;
  }
  .summary-card   { padding: 1.1rem 1.25rem; }
  .income-card    { border-top: 3px solid var(--color-green); }
  .expense-card   { border-top: 3px solid var(--color-coral); }
  .net-card       { border-top: 3px solid var(--color-primary); }

  .summary-label  { font-size: .75rem; font-weight: 700; text-transform: uppercase; letter-spacing: .05em; color: var(--color-text-muted); margin-bottom: .6rem; }
  .summary-row    { display: flex; align-items: center; gap: .9rem; flex-wrap: wrap; }
  .summary-sub    { font-size: .7rem; color: var(--color-text-muted); text-transform: uppercase; letter-spacing: .04em; margin-bottom: .15rem; }
  .summary-val    { font-size: 1.4rem; font-weight: 800; }
  .summary-val.green  { color: var(--color-green); }
  .summary-val.coral  { color: var(--color-coral); }
  .summary-val.bold   { color: var(--color-text); }
  .summary-arrow  { font-size: 1.1rem; color: var(--color-text-muted); }
  .summary-sep    { width: 1px; height: 40px; background: var(--color-border); }
  .summary-diff   { font-size: .75rem; font-weight: 700; padding: .2rem .5rem; border-radius: 999px; background: #FFEBE6; color: var(--color-coral); }
  .summary-diff.positive { background: #E3FCEF; color: var(--color-green); }
  .summary-note   { font-size: .7rem; color: var(--color-text-muted); margin-top: .5rem; }

  /* ── Category bar chart ── */
  .cat-row { display: flex; align-items: center; gap: .75rem; padding: .4rem 0; border-top: 1px solid var(--color-border); }
  .cat-name { font-size: .8rem; font-weight: 600; min-width: 130px; }
  .cat-bar-wrap { flex: 1; height: 8px; background: var(--color-border); border-radius: 999px; overflow: hidden; }
  .cat-bar  { height: 100%; border-radius: 999px; transition: width .4s; }
  .cat-vals { display: flex; gap: .3rem; align-items: center; min-width: 160px; }
  .cat-actual  { font-weight: 700; font-size: .8rem; }
  .cat-of      { color: var(--color-text-muted); font-size: .75rem; }
  .cat-budget  { font-size: .8rem; color: var(--color-text-muted); }
  .cat-pct     { font-size: .72rem; color: var(--color-text-muted); }

  /* ── Line-item table ── */
  .table-header  { display: flex; justify-content: space-between; align-items: center; margin-bottom: .75rem; flex-wrap: wrap; gap: .5rem; }
  .table-filters { display: flex; gap: .5rem; }
  .filter-select {
    padding: .4rem .65rem;
    border: 1.5px solid var(--color-border);
    border-radius: var(--radius);
    font-size: .8rem;
    background: var(--color-surface);
    color: var(--color-text);
  }

  .budget-table { font-size: .82rem; }
  .bt-head {
    display: grid;
    grid-template-columns: 130px 1fr 100px 100px 100px;
    gap: .5rem;
    padding: .4rem .5rem;
    font-size: .7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .05em;
    color: var(--color-text-muted);
    border-bottom: 2px solid var(--color-border);
  }
  .bt-row {
    display: grid;
    grid-template-columns: 130px 1fr 100px 100px 100px;
    gap: .5rem;
    padding: .4rem .5rem;
    border-bottom: 1px solid var(--color-border);
    transition: background .1s;
  }
  .bt-row:hover     { background: var(--color-bg); }
  .bt-row.income-row { background: #F8FFFE; }
  .bt-cat  { display: flex; align-items: center; gap: .35rem; font-size: .75rem; color: var(--color-text-muted); }
  .cat-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
  .bt-item { font-weight: 500; }
  .right   { text-align: right; }
  .bold    { font-weight: 700; }
  .variance      { font-size: .75rem; font-weight: 700; }
  .variance.good { color: var(--color-green); }
  .variance.bad  { color: var(--color-coral); }
  .bt-total {
    display: grid;
    grid-template-columns: 130px 1fr 100px 100px 100px;
    gap: .5rem;
    padding: .5rem .5rem;
    font-weight: 700;
    border-top: 2px solid var(--color-text);
  }
  .bt-empty { padding: 1rem; text-align: center; color: var(--color-text-muted); }

  .footnote { font-size: .75rem; color: var(--color-text-muted); margin-top: 1rem; }
  .footnote code { background: var(--color-bg); padding: .1rem .3rem; border-radius: 3px; }
</style>
