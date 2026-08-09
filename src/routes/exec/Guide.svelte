<script>
  /**
   * Guide.svelte — Interactive Executive Operations Guide
   *
   * Pulls live data from stores so the guide always reflects the actual
   * current board, upcoming events, and open projects. Each program
   * section links directly to the relevant tool or page.
   */
  import { members, projects, events } from '$lib/stores.js'

  // ── Active section for sticky TOC ──
  let activeSection = 'overview'

  function scrollTo(id) {
    document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    activeSection = id
  }

  // ── Live data derived from stores ──
  const today = new Date()

  $: board = $members.filter(m => m.committee === 'Executive Board')
  $: boardByRole = Object.fromEntries(board.map(m => [m.role, m]))

  $: nextEvents = $events
    .filter(e => new Date(e.date + 'T00:00:00') >= today)
    .sort((a, b) => new Date(a.date) - new Date(b.date))
    .slice(0, 4)

  $: openProjects = $projects.filter(p => p.status !== 'Complete')

  // Map programs to their project entries
  const programProjectMap = {
    'read-a-thon':     'Read-a-Thon',
    '5k':              'Tiger 5K',
    'garden':          'Garden Club',
    'multicultural':   'Multicultural Night',
    'teacher-app':     'Teacher Appreciation',
  }

  function findProject(keyword) {
    return $projects.find(p => p.title.toLowerCase().includes(keyword.toLowerCase()))
  }

  const fmtDate = (d) => d ? new Date(d + 'T00:00:00').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }) : ''

  // ── TOC sections ──
  const toc = [
    { id: 'overview',     label: '🏫 Overview' },
    { id: 'board-roles',  label: '👥 Board Roles' },
    { id: 'calendar',     label: '📅 Annual Calendar' },
    { id: 'programs',     label: '🎪 Programs Playbook' },
    { id: 'fundraising',  label: '💰 Fundraising' },
    { id: 'finance',      label: '🏦 Finance & Tools' },
    { id: 'systems',      label: '🔧 Systems & Logins' },
    { id: 'google-api',   label: '🔌 Google Integration' },
    { id: 'deploy',       label: '🌐 Publishing the Site' },
    { id: 'handoff',      label: '🔄 Year-End Handoff' },
    { id: 'lessons',      label: '💡 Lessons Learned' },
  ]
</script>

<div class="guide-layout">

  <!-- ── TOC sidebar ── -->
  <aside class="toc">
    <div class="toc-title">In This Guide</div>
    {#each toc as item}
      <button class="toc-link" class:active={activeSection === item.id} on:click={() => scrollTo(item.id)}>
        {item.label}
      </button>
    {/each}
  </aside>

  <!-- ── Content ── -->
  <div class="guide-content">

    <!-- ══ OVERVIEW ══ -->
    <section id="overview" class="guide-section">
      <div class="section-badge">Operations Guide</div>
      <h1>Roxboro Elementary PTA</h1>
      <p class="lead">
        This guide is your complete operational reference. Unlike a static PDF, it's connected to
        the live data in this hub — board members, upcoming events, and open projects appear here
        in real time. Update the data in the relevant pages and this guide updates too.
      </p>

      <div class="info-grid">
        <div class="info-card">
          <div class="info-icon">📍</div>
          <div>
            <strong>Roxboro Elementary School</strong><br>
            3060 Dorchester Rd, Cleveland Heights, OH 44118<br>
            EIN: 34-6559674 (501(c)(3) non-profit)
          </div>
        </div>
        <div class="info-card">
          <div class="info-icon">📅</div>
          <div>
            <strong>Next Up</strong><br>
            {#each nextEvents.slice(0,2) as ev}
              <span class="next-event">{ev.title} — {fmtDate(ev.date)}</span><br>
            {:else}
              <span style="color:var(--color-text-muted)">No upcoming events scheduled</span>
            {/each}
          </div>
        </div>
        <div class="info-card">
          <div class="info-icon">📋</div>
          <div>
            <strong>Open Projects</strong><br>
            {openProjects.length} active / in planning
            <br><a href="/projects">View all projects →</a>
          </div>
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ BOARD ROLES ══ -->
    <section id="board-roles" class="guide-section">
      <h2>👥 Board Roles</h2>
      <p>All board positions carry a <strong>three-year term limit</strong> per bylaws. Track which year each officer is in — this matters for succession planning.</p>

      {#each [
        { role: 'President', time: '5–10 hrs/month', color: '#0052CC',
          duties: ['Chairs all general meetings and sets agendas', 'Primary relationship with the school principal', 'Signs checks (dual signature with Treasurer)', 'Represents PTA publicly; fills vacant committee chairs', 'Oversees the nominating committee each spring'],
          dayOne: ['Access to PTA email account', 'Signature authority on bank account (in-person branch visit)', 'Copies of current bylaws and last two years\' meeting minutes', 'Access to this hub and Google Drive'] },
        { role: 'Vice President', time: '3–6 hrs/month', color: '#36B37E',
          duties: ['Covers for President when absent', 'Manages after-school enrichment program scheduling', 'Oversees scholarship applications for enrichment programs', 'Manages SignUpGenius for major events', 'Recruits and tracks committee chairs and volunteers'] ,
          dayOne: ['SignUpGenius login', 'Enrichment vendor contacts (ArtHouse, Swoosh, Wizbang)', 'Room parent program overview from outgoing VP'] },
        { role: 'Treasurer', time: '3–5 hrs/month; more during audit & year-end', color: '#FF5630',
          duties: ['Maintains budget in Quicken; prepares monthly actuals vs. budget report', 'Processes all reimbursements (dual authorization required)', 'Manages GiveBacks for fundraiser payments', 'Prepares annual budget proposal (approved at May meeting)', 'Conducts or coordinates annual financial audit', 'Files Ohio PTA annual report and pays dues on time'] ,
          dayOne: ['Bank account signer change (in-person, with outgoing Treasurer)', 'Quicken login and file backup', 'GiveBacks admin access', 'Year-end financial report signed by both treasurers'] },
        { role: 'Communications Secretary', time: '2–4 hrs/month; spikes before events', color: '#00B8D9',
          duties: ['Drafts and sends monthly email newsletters + event reminders', 'Maintains the parent contact list / mailing list', 'Promotes events via school channels, community boards', 'Manages website updates for this hub'] ,
          dayOne: ['PTA email account and mailing list platform credentials', 'Current subscriber / contact list', 'School media and communication guidelines'] },
        { role: 'Recording Secretary', time: '2–3 hrs/month', color: '#6554C0',
          duties: ['Records minutes at all general and special meetings', 'Distributes draft minutes within one week of each meeting', 'Brings minutes for approval at the next meeting; files approved copies', 'Maintains the document archive (physical + Google Drive)', 'Retains all records for a minimum of 6 years (Ohio PTA requirement)'] ,
          dayOne: ['Access to document archive and Google Drive', 'Meeting minutes template (see Documents page)', 'Minutes YAML template: run python tools/minutes_generator.py --template'] },
        { role: 'PTA Council Delegate', time: '2–3 hrs/month', color: '#FF991F',
          duties: ['Attends monthly Heights PTA Council meetings (~1x/month, usually Tuesdays)', 'Votes on district-level PTA matters on behalf of Roxboro', 'Coordinates district events: Tiger 5K, Spelling Bee, Prom Closet', 'Relays grant opportunities back to the board'] ,
          dayOne: ['Contact info for Heights PTA Council coordinator', 'Calendar of district council meeting dates', 'Overview of current district initiatives'] },
      ] as roleInfo}
        {@const boardMember = boardByRole[roleInfo.role]}
        <div class="role-card" style="border-left-color:{roleInfo.color}">
          <div class="role-header">
            <div>
              <h3 class="role-title">{roleInfo.role}</h3>
              <span class="role-time">⏱ {roleInfo.time}</span>
            </div>
            {#if boardMember}
              <div class="role-current">
                <div class="role-avatar" style="background:{roleInfo.color}">
                  {boardMember.firstName[0]}{boardMember.lastName[0]}
                </div>
                <div>
                  <div class="role-person">{boardMember.firstName} {boardMember.lastName}</div>
                  {#if boardMember.termYear}
                    <div class="role-term">Year {boardMember.termYear} of 3</div>
                  {/if}
                </div>
              </div>
            {:else}
              <div class="role-vacant">⚠ VACANT — <a href="/members">Add to Members</a></div>
            {/if}
          </div>

          <div class="role-body">
            <div class="role-col">
              <div class="role-col-head">Ongoing responsibilities</div>
              <ul class="role-list">
                {#each roleInfo.duties as d}<li>{d}</li>{/each}
              </ul>
            </div>
            <div class="role-col">
              <div class="role-col-head">Day-one checklist</div>
              <ul class="role-list">
                {#each roleInfo.dayOne as d}<li>{d}</li>{/each}
              </ul>
            </div>
          </div>
        </div>
      {/each}

      <div class="guide-tip">
        <strong>Credential handoff rule:</strong> Every shared login (PTA email, GiveBacks, SignUpGenius, Google) must be transferred at transition.
        <strong>Change all passwords</strong> when the board turns over. Departing officers should not retain active login access.
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ CALENDAR ══ -->
    <section id="calendar" class="guide-section">
      <h2>📅 Annual Calendar</h2>
      <p>Approximate dates — confirm against the school calendar each year. All events live on the <a href="/events">Events page</a>.</p>

      <div class="calendar-grid">
        {#each [
          { month: 'July', color: '#FF991F', items: ['Fiscal year begins (July 1)', 'Year-end audit and transition complete', 'Incoming board finalizes budget proposal'] },
          { month: 'August', color: '#36B37E', items: ['Back-to-School Cookout prep', 'Confirm enrichment program vendors', 'Finalize committee structure and chair assignments'] },
          { month: 'September', color: '#0052CC', items: ['Back-to-School Cookout 🎉', 'First general meeting — budget vote', 'PTA dues collection opens', 'Read-a-Thon prep begins', 'Book Vending Machine restocked'] },
          { month: 'October', color: '#FF5630', items: ['Read-a-Thon (primary fundraiser, ~2 weeks) 🏃', 'Book Fair (aligned with Multicultural Night)', 'Halloween / Fall Fest 🎃', 'Homecoming Parade'] },
          { month: 'November', color: '#6554C0', items: ['Read-a-Thon closes; totals tallied', 'Donuts with Grownups 🍩', 'Teacher Holiday Gift Drive opens', 'Ohio PTA dues paid', 'Annual financial audit', 'Fundraising Exploratory Committee forms for next year'] },
          { month: 'December', color: '#00B8D9', items: ['Teacher Gift Drive closes; gift cards distributed', 'K–1 Game Night', 'Diversity Book Club holiday read-aloud', 'Community Meal 🍽'] },
          { month: 'January', color: '#FF7AB2', items: ['Mid-year budget review at general meeting', 'Sweetheart Dance planning begins', 'Tiger 5K planning committee first meeting', 'Nominating committee groundwork'] },
          { month: 'February', color: '#FF5630', items: ['Sweetheart Dance 💕', 'Black History Month Assembly', 'Read-a-Thon planning kickoff for next year'] },
          { month: 'March', color: '#36B37E', items: ['Multicultural Night + Book Fair (+ Kindergarten Info Night) 🌍', 'Teacher/Staff Conference Luncheon', 'Budget update presented to members', 'Nominating committee formed', 'Literacy Night 📖'] },
          { month: 'April', color: '#FF991F', items: ['Teacher Appreciation Week planning', '5th Grade Trip logistics', 'Candidate slate circulated (1 week before May meeting)', 'Run @ Recess Club (Fridays)'] },
          { month: 'May', color: '#0052CC', items: ['Annual elections at May general meeting 🗳', 'Teacher Appreciation Week 🍎', 'Tiger 5K 🏅', '5th Grade Trip & Ceremony 🎓', 'Year-end budget report', 'Transition process begins'] },
          { month: 'June', color: '#6554C0', items: ['Fiscal year closes June 30', 'Final bank reconciliation', 'Year-end financial report (signed by both treasurers)', 'Record transfer meeting with incoming board'] },
        ] as month}
          <div class="month-card" style="border-top-color:{month.color}">
            <div class="month-name" style="color:{month.color}">{month.month}</div>
            <ul class="month-list">
              {#each month.items as item}<li>{item}</li>{/each}
            </ul>
          </div>
        {/each}
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ PROGRAMS ══ -->
    <section id="programs" class="guide-section">
      <h2>🎪 Programs Playbook</h2>
      <p>Runbooks for every recurring program. Each card shows the associated project in this hub — click to open it.</p>

      {#each [
        { key: 'Read-a-Thon', icon: '📚', when: 'October (~2 weeks)', budget: '$2,400 expense / $15k+ income',
          lead: 'Fundraising chair + Communications Secretary',
          platform: 'GiveBacks',
          steps: ['Set goal ($15k minimum; propose a stretch goal like $18k for a whole-school event)', 'Register on GiveBacks; set up student pledge pages', 'Announce theme (e.g., space, superheroes) at Back-to-School Cookout', 'Send kickoff email with student links + QR codes for families', 'Post weekly progress updates; last week drives ~50% of total', 'Close fundraiser; export CSV → run fundraiser_tracker.py for final report'],
          tips: 'GiveBacks fee is ~2–3% — budget for it. Reframe as "largest fundraiser" (not only) to preserve optionality.' },
        { key: 'Multicultural Night', icon: '🌍', when: 'March (~6–7:30 pm, also Kindergarten Info Night)', budget: '$2,000',
          lead: 'Multicultural Night Chair',
          platform: 'SignUpGenius (table sign-ups)',
          steps: ['Book drum performer early (Olugbala Manns has returned annually)', 'Register Book Fair with Scholastic; co-locate for foot traffic', 'Recruit cultural table hosts (offer co-host option for families with comfort concerns)', 'Coordinate with school office — this also serves as Kindergarten Info Night', 'Print signage at South Euclid Library (~$20)', 'Arrange catering (Dewys Pizza has worked well)'],
          tips: 'Family Cultural Table Support budget ($1,000) was 91% unspent in 2025-26. Increase outreach and offer financial support earlier.' },
        { key: 'Tiger 5K', icon: '🏅', when: 'May (third Saturday)', budget: '$1,200 expense / ~$2,000 income',
          lead: 'One Roxboro rep on district planning committee',
          platform: 'District-managed (Heights PTA Council)',
          steps: ['Show up to the first district planning meeting in January (Kensington Pub, ~7:30pm)', 'Attend ~5-6 planning meetings through spring', 'Promote the event to Roxboro families and staff', 'Encourage Run @ Recess Club participation for student enthusiasm'],
          tips: 'Highest ROI event per hour of work. Showing up in January is the entire commitment.' },
        { key: 'Teacher Gift Drive', icon: '🎁', when: 'November–December (holiday)', budget: '$2,000 (pass-through)',
          lead: 'Volunteer lead (2–3 people)',
          platform: 'GiveBacks (QR code)',
          steps: ['Announce QR code at Halloween party (gives 6–8 weeks collection window)', 'Get complete staff list from school office (all staff, not just teachers)', 'Track donations in GiveBacks; match total to gift card amounts', 'Purchase gift cards; create distribution checklist with staff signatures', 'Distribute and collect signatures; replace any missing cards immediately'],
          tips: 'One card went missing in 2025-26. A signed distribution checklist prevents disputes.' },
        { key: 'Garden Club', icon: '🌱', when: 'Three sessions (fall/winter/spring)', budget: '$2,250/year',
          lead: 'Brandy Hudelson (ongoing)',
          platform: 'Google Forms (registration)',
          steps: ['Open registration each session; Junior Garden Club fills immediately — have a waitlist ready', 'Coordinate supply purchases (budget: $1,800 for learning garden)', 'Harvest produce; distribute at community events and donate overflow to Heights Emergency Food Center', 'Consider expanding to meet demand — waitlist is real every session'],
          tips: 'Produces direct community impact (food access). Consider grant funding for expansion.' },
        { key: 'Sweetheart Dance', icon: '💕', when: 'February (week of Valentine\'s Day)', budget: '$650',
          lead: 'Dance chair + volunteers',
          platform: 'SignUpGenius (volunteers)',
          steps: ['Choose a theme by December (Barbie/Ken 2026 worked well)', 'Ask Chipotle (Cedar location) for a catering donation', 'Build photo booth props matching the theme (cardboard + paint)', 'Plan balloon drop; coordinate Garden Club craft table', 'Sell tickets or make it free — check last year\'s approach'],
          tips: 'A themed event with a photo booth and balloon drop gets the best attendance.' },
        { key: 'Black History Month Assembly', icon: '✊', when: 'February', budget: '$600',
          lead: 'Diversity Committee + Enrichment chair',
          platform: 'Direct vendor contract',
          steps: ['Contact Cleveland Association of Black Storytellers by November', 'Book two storytellers; split K–2 and 3–5 for smaller groups', 'Budget: $150/teller × 2 tellers × 2 groups = $600 total', 'Requires a motion at the preceding board meeting if not pre-budgeted', 'Coordinate with principal for assembly scheduling'],
          tips: 'Splitting into two smaller groups (by grade band) makes it more engaging and intimate.' },
      ] as prog}
        {@const proj = findProject(prog.key)}
        <div class="program-card card">
          <div class="program-header">
            <span class="program-icon">{prog.icon}</span>
            <div class="program-meta">
              <h3 class="program-name">{prog.key}</h3>
              <div class="program-details">
                <span>📅 {prog.when}</span>
                <span>💰 {prog.budget}</span>
                <span>👤 {prog.lead}</span>
                <span>🔧 {prog.platform}</span>
              </div>
            </div>
            {#if proj}
              <a href="/projects" class="btn btn-ghost btn-sm program-link">View Project →</a>
            {/if}
          </div>

          <details class="program-details-block">
            <summary class="program-summary">How to run it</summary>
            <ol class="program-steps">
              {#each prog.steps as step}<li>{step}</li>{/each}
            </ol>
            <div class="program-tip">💡 {prog.tips}</div>
          </details>
        </div>
      {/each}
    </section>

    <div class="section-divider"></div>

    <!-- ══ FUNDRAISING ══ -->
    <section id="fundraising" class="guide-section">
      <h2>💰 Fundraising Overview</h2>

      <div class="two-col">
        <div>
          <h3>2025-26 Income Actuals</h3>
          <table class="guide-table">
            <thead><tr><th>Source</th><th>Budgeted</th><th>Actual</th></tr></thead>
            <tbody>
              {#each [
                ['Read-a-Thon', '$15,000', '$15,800'],
                ['Book Sale', '$1,500', '$2,380'],
                ['Tiger 5K', '$1,200', '$2,000'],
                ['Teacher Gift Drive', '$2,000', '$2,864'],
                ['Donations', '—', '$1,501'],
                ['Garden Club Tuition', '$1,800', '$780'],
                ['PTA Dues', '$440', '$433'],
                ['Swag', '$1,800', '$175'],
                ['Yearbooks', '$200', '$80'],
              ] as [item, bud, act]}
                <tr><td>{item}</td><td class="num">{bud}</td><td class="num bold">{act}</td></tr>
              {/each}
              <tr class="total-row"><td>Total</td><td class="num">$24,540</td><td class="num bold">$26,012</td></tr>
            </tbody>
          </table>
          <p class="table-note">Data through March 2026. See <a href="/budget">Budget page</a> for full detail.</p>
        </div>
        <div>
          <h3>Fundraising Strategy</h3>
          <ul class="guide-list">
            <li><strong>Read-a-Thon</strong> is the primary fundraiser. Protect it — schedule it early October, well before the holiday fundraising fatigue season.</li>
            <li><strong>Stretch goals</strong> (a whole-school event at $18k) dramatically boost the final week of the Read-a-Thon. Use them.</li>
            <li><strong>GiveBacks platform fee</strong> is ~2–3%. Budget gross; report net. The $423 fee in 2025-26 was expected.</li>
            <li><strong>Swag significantly underperformed</strong> ($175 vs. $1,800 budget). Either reduce the expectation or redesign the offering.</li>
            <li><strong>Tiger 5K</strong> is the best ROI event — ~$2,000 for showing up to ~6 planning meetings. Never skip it.</li>
            <li><strong>Teacher Gift Drive</strong> is a pass-through (income ≈ expenses). Don't count it in operating revenue.</li>
          </ul>
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ FINANCE & TOOLS ══ -->
    <section id="finance" class="guide-section">
      <h2>🏦 Finance & Tools</h2>

      <div class="tool-cards">
        <div class="tool-card">
          <div class="tool-icon">🏦</div>
          <h3>Bank Account</h3>
          <p>Requires two authorized signers on all checks/disbursements.</p>
          <ul class="tool-list">
            <li>Update signers immediately after elections (in-person branch visit, both outgoing and incoming)</li>
            <li>Never let more than one month pass without a reconciliation</li>
          </ul>
        </div>
        <div class="tool-card">
          <div class="tool-icon">📊</div>
          <h3>Quicken (~$78/yr)</h3>
          <p>Primary accounting software. All income and expenses categorized by budget line.</p>
          <ul class="tool-list">
            <li>Export monthly for board report</li>
            <li>Export full year P&amp;L for annual audit</li>
            <li>Export CSV → run <code>python tools/budget_report.py</code> for a rich terminal summary</li>
          </ul>
        </div>
        <div class="tool-card">
          <div class="tool-icon">💳</div>
          <h3>GiveBacks</h3>
          <p>Payment processing: Read-a-Thon pledges, PTA dues, event tickets, Teacher Gift Drive.</p>
          <ul class="tool-list">
            <li>Export donations CSV → run <code>python tools/fundraiser_tracker.py</code> for live progress report</li>
            <li>Syncs with 12,000+ banks; platform fee ~2–3%</li>
            <li>Login: PTA email account</li>
          </ul>
        </div>
        <div class="tool-card">
          <div class="tool-icon">✍️</div>
          <h3>SignUpGenius (free)</h3>
          <p>Volunteer sign-ups for Teacher Luncheon, events, committees.</p>
          <ul class="tool-list">
            <li>Export responses → run <code>python tools/roster_import.py</code> to clean the list</li>
            <li>Login: PTA email account</li>
          </ul>
        </div>
      </div>

      <h3 style="margin-top:1.5rem">Budget Calendar</h3>
      <table class="guide-table">
        <thead><tr><th>Action</th><th>When</th></tr></thead>
        <tbody>
          {#each [
            ['Proposed budget presented to members', 'April/May meeting'],
            ['Budget approved by members', 'May or September meeting'],
            ['Ohio PTA dues paid', 'September/October'],
            ['Mid-year budget review', 'January meeting'],
            ['Annual financial audit', 'November or upon year-end'],
            ['Year-end financial report (signed by both treasurers)', 'June'],
          ] as [action, when]}
            <tr><td>{action}</td><td><strong>{when}</strong></td></tr>
          {/each}
        </tbody>
      </table>
    </section>

    <div class="section-divider"></div>

    <!-- ══ SYSTEMS & LOGINS ══ -->
    <section id="systems" class="guide-section">
      <h2>🔧 Systems &amp; Logins</h2>
      <p>Every shared account must be transferred at board transition. <strong>Change all passwords when the board turns over.</strong></p>

      <table class="guide-table systems-table">
        <thead><tr><th>System</th><th>Purpose</th><th>Where to find it</th></tr></thead>
        <tbody>
          {#each [
            ['PTA Email Account', 'Central login for almost everything', 'Outgoing Communications Secretary'],
            ['GiveBacks', 'Fundraising payments, dues, event tickets', 'app.givebacks.com — PTA email login'],
            ['Quicken', 'Accounting', 'Outgoing Treasurer\'s machine + backup file'],
            ['SignUpGenius', 'Volunteer scheduling', 'signupgenius.com — PTA email login'],
            ['Google Drive', 'Document storage and sharing', 'drive.google.com — PTA Google account'],
            ['Google Forms', 'Sign-up forms (clubs, events)', 'PTA Google account'],
            ['Scholastic Book Fairs', 'Book fair registration', 'scholastic.com/bookfairs — new registration each year'],
            ['This Hub (GitHub + Netlify)', 'Ops hub source code and hosting', 'See Deploy section below'],
            ['This Hub — Board Sign-In', 'Google sign-in required to view /exec', 'Sign in with your Google account when prompted; admin setup is README → Part E'],
          ] as [sys, purpose, where]}
            <tr><td><strong>{sys}</strong></td><td>{purpose}</td><td>{where}</td></tr>
          {/each}
        </tbody>
      </table>
    </section>

    <div class="section-divider"></div>

    <!-- ══ GOOGLE API ══ -->
    <section id="google-api" class="guide-section">
      <h2>🔌 Google Calendar &amp; Drive Integration</h2>
      <p>
        The Python tools can sync with Google Drive and Google Calendar. This is optional — the hub works fully without it —
        but it lets you auto-upload minutes to Drive and push events to a shared PTA calendar.
      </p>

      <div class="steps-block">
        <h3>One-time setup (~20 minutes)</h3>
        <ol class="setup-steps">
          <li>
            <strong>Create a Google Cloud project</strong><br>
            Go to <a href="https://console.cloud.google.com" target="_blank" rel="noopener">console.cloud.google.com</a> →
            "New Project" → name it "Roxboro PTA Hub" → Create.
          </li>
          <li>
            <strong>Enable the APIs you need</strong><br>
            In the project: APIs &amp; Services → Library → search and enable:
            <ul><li>Google Drive API</li><li>Google Calendar API</li></ul>
          </li>
          <li>
            <strong>Create OAuth 2.0 credentials</strong><br>
            APIs &amp; Services → Credentials → "+ Create Credentials" → OAuth client ID →
            Application type: <em>Desktop app</em> → Name it "PTA Hub CLI" → Create.<br>
            Download the JSON file (it'll be named something like <code>client_secret_…json</code>).
            Save it to your project as <code>.google_credentials.json</code>.
          </li>
          <li>
            <strong>Add your PTA Google account as a test user</strong><br>
            APIs &amp; Services → OAuth consent screen → Test users → Add the PTA Gmail address.
          </li>
          <li>
            <strong>Copy credentials to your .env file</strong><br>
            Open <code>.env</code> and fill in:
            <pre class="code-block">GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret-here
GOOGLE_DRIVE_FOLDER_ID=the-folder-id-from-drive-url</pre>
            The Drive folder ID is the long string in the URL when you open a folder:
            <code>drive.google.com/drive/folders/<strong>THIS-PART</strong></code>
          </li>
          <li>
            <strong>First-run authentication</strong><br>
            The first time you run a Google-connected tool, a browser window will open asking you
            to approve access. Sign in with the PTA Google account. After approval, a token is
            saved locally so you don't need to do this again.
            <pre class="code-block">source venv/bin/activate
python tools/drive_sync.py --folder docs/</pre>
          </li>
        </ol>

        <div class="guide-tip">
          <strong>Security note:</strong> Never commit <code>.env</code> or <code>.google_credentials.json</code> to git.
          Both are already in <code>.gitignore</code>. When handing off, transfer these files directly
          (via USB, AirDrop, or encrypted email) — not through Slack or unencrypted email.
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ DEPLOY ══ -->
    <section id="deploy" class="guide-section">
      <h2>🌐 Publishing the Website (Netlify)</h2>
      <p>The web app is a static site — it builds to plain HTML/CSS/JS files and can be hosted for free on Netlify.</p>

      <div class="steps-block">
        <h3>Option A: Drag-and-drop deploy (easiest, no account needed)</h3>
        <ol class="setup-steps">
          <li>Open Terminal in the project folder: <code>cd ~/Projects/PTA</code></li>
          <li>Build the site: <code>npm run build</code> → creates a <code>dist/</code> folder</li>
          <li>Go to <a href="https://app.netlify.com/drop" target="_blank" rel="noopener">app.netlify.com/drop</a></li>
          <li>Drag the entire <code>dist/</code> folder onto the browser window</li>
          <li>Netlify gives you a URL like <code>https://random-name-12345.netlify.app</code></li>
          <li>Optionally rename it to something like <code>https://roxel-pta.netlify.app</code> in Site Settings</li>
        </ol>

        <h3 style="margin-top:1rem">Option B: GitHub auto-deploy (recommended for ongoing updates)</h3>
        <ol class="setup-steps">
          <li>Push this project to a GitHub repository (private is fine)</li>
          <li>Create a free account at <a href="https://netlify.com" target="_blank" rel="noopener">netlify.com</a></li>
          <li>"Add new site" → "Import from Git" → connect GitHub → select the repo</li>
          <li>Set build settings:
            <ul>
              <li>Build command: <code>npm run build</code></li>
              <li>Publish directory: <code>dist</code></li>
            </ul>
          </li>
          <li>Deploy. Every time you push a change to GitHub, Netlify rebuilds and deploys automatically.</li>
        </ol>

        <h3 style="margin-top:1rem">Custom domain</h3>
        <p>In Netlify: Site Settings → Domain Management → Add custom domain. You can use a free <code>.netlify.app</code> subdomain or point a domain you own.</p>

        <div class="guide-tip">
          <strong>Note on data:</strong> The web app stores all data in your browser (localStorage). When you redeploy,
          the <em>code</em> updates but the <em>data</em> (projects, events, members) stays in whatever browser you used.
          To move data between computers, use the Python tools to generate exports from your source data files.
          A future improvement would be to add a backend (Supabase, PocketBase) for multi-user shared state.
        </div>
      </div>
    </section>

    <div class="section-divider"></div>

    <!-- ══ HANDOFF ══ -->
    <section id="handoff" class="guide-section">
      <h2>🔄 Year-End Transition Checklist</h2>
      <p>Complete this checklist in May–June before outgoing officers leave. The transition meeting should include all outgoing and incoming board members <em>and</em> the principal.</p>

      {#each [
        { title: '💰 Financial', items: [
          'Final bank reconciliation completed',
          'Year-end budget vs. actuals report prepared',
          'Year-end report signed by both outgoing and incoming Treasurer',
          'Bank account signers updated (in-person branch visit)',
          'GiveBacks credentials transferred; old officer removed',
          'Quicken file backed up and transferred to incoming Treasurer',
          'All outstanding reimbursements settled',
          'Ohio PTA annual report filed',
          'Annual financial audit completed and documented',
        ]},
        { title: '📄 Records', items: [
          'All meeting minutes filed and approved',
          'Budget spreadsheets archived (named with fiscal year)',
          'All vendor contracts / agreements archived',
          'Tax Exempt Certificate confirmed current (on file in Documents)',
          'Google Drive organized and shared with incoming board',
          'Physical records boxed and labeled (retain 6 years)',
        ]},
        { title: '🔑 Systems Access', items: [
          'PTA email account credentials transferred',
          'GiveBacks login transferred',
          'SignUpGenius login transferred',
          'Google Drive / Google account access updated',
          'This hub: incoming officers added as collaborators; departing removed',
          'Old passwords changed on all shared accounts',
        ]},
        { title: '👥 People & Programs', items: [
          'All committee chairs identified for next year (gaps documented)',
          'Vendor relationships confirmed: enrichment, performers, vendors',
          'Garden Club lead confirmed for next year',
          'Diversity Committee lead confirmed',
          'Fundraising plan for next year approved or in draft',
          'Tiger 5K representative identified',
          'Nominating committee process complete; all roles filled',
          'Teacher Appreciation Week chair recruited (do not let this slip to April)',
        ]},
        { title: '🧠 Knowledge Transfer', items: [
          'In-person transition meeting held (all board + principal)',
          'Each officer had 1:1 with their successor',
          'Lessons learned documented (update the Lessons Learned section below)',
          'This Guide updated with current-year info',
          'Python tools tested; README updated',
          'Incoming board added to Heights PTA Council contacts',
        ]},
      ] as section}
        <div class="checklist-card card">
          <h3 class="checklist-title">{section.title}</h3>
          <div class="checklist-items">
            {#each section.items as item}
              <label class="check-item">
                <input type="checkbox" class="check-box" />
                <span>{item}</span>
              </label>
            {/each}
          </div>
        </div>
      {/each}
    </section>

    <div class="section-divider"></div>

    <!-- ══ LESSONS LEARNED ══ -->
    <section id="lessons" class="guide-section">
      <h2>💡 Lessons Learned — 2025-26</h2>

      <div class="lessons-grid">
        <div class="lesson-card worked">
          <h3>✅ What Worked Well</h3>
          <ul class="lesson-list">
            <li><strong>Read-a-Thon stretch goal</strong> ($18k = winter party) drove significant final-week fundraising momentum. Keep it.</li>
            <li><strong>Tiger 5K</strong>: $2,000 for ~6 planning meetings. Worth it every year. Never skip it.</li>
            <li><strong>Teacher Gift Drive QR code at Halloween</strong>: 6–8 week window → higher total donations.</li>
            <li><strong>Multicultural Night + Kindergarten Info Night</strong>: Combining events raised attendance at both.</li>
            <li><strong>Book Fair co-located with Multicultural Night</strong>: Reduced evening conflicts for families.</li>
            <li><strong>Community Meal (Thanksgiving)</strong>: Free family photos + dinner. Low cost, high community impact.</li>
            <li><strong>Garden Club produce distribution</strong>: Direct food access for families. The fence grant from 2024-25 paid off.</li>
          </ul>
        </div>
        <div class="lesson-card improve">
          <h3>⚠️ Needs Improvement</h3>
          <ul class="lesson-list">
            <li><strong>Teacher Appreciation Week had no chair.</strong> Start recruiting this in January. It's consistently the hardest role to fill.</li>
            <li><strong>Swag severely underperformed</strong> ($175 vs. $1,800 budget). Redesign the offering or cut the budget expectation.</li>
            <li><strong>Garden Club tuition missed target</strong> ($780 vs. $1,800). Review enrollment caps and pricing model.</li>
            <li><strong>Family Cultural Table Support underspent</strong> ($87 of $1,000). Improve outreach; offer proactive financial support earlier.</li>
            <li><strong>Gift card went missing</strong> during Teacher Gift Drive distribution. Use a signed receipt checklist for every staff member.</li>
            <li><strong>PTA Council Delegate was vacant</strong> for the first half of the year. Fill this role before school starts.</li>
          </ul>
        </div>
      </div>

      <div class="lesson-card notes" style="margin-top:1rem">
        <h3>📝 Operational Notes for Incoming Board</h3>
        <ul class="lesson-list">
          <li><strong>Principal transition:</strong> Longtime principal retired end of 2025-26. Build the relationship with the new principal proactively — this partnership is foundational.</li>
          <li><strong>Remote meeting backup:</strong> January 2026 moved remote (inclement weather) with 13 attendees and quorum maintained. Have Google Meet / Zoom ready for winter months.</li>
          <li><strong>Community sensitivity:</strong> Immigration concerns in early 2026 created anxiety. Board approach: acknowledge concerns, defer to district guidance on official comms, don't amplify rumors, encourage individual resource sharing. Use this as the default playbook for politically sensitive issues.</li>
          <li><strong>Childcare at meetings:</strong> $250 budgeted for childcare at meetings — this increases participation from parents with young children. Don't cut it.</li>
        </ul>
      </div>
    </section>

    <div style="height:4rem"></div>
  </div>
</div>

<style>
  /* ── Layout ── */
  .guide-layout {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 2rem;
    align-items: start;
    max-width: 1100px;
  }

  /* ── TOC ── */
  .toc {
    position: sticky;
    top: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: 2px;
    padding: 1rem;
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-radius: var(--radius-lg);
    font-size: .8rem;
  }
  .toc-title {
    font-size: .65rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: .1em;
    color: var(--color-text-muted);
    margin-bottom: .5rem;
    padding-bottom: .4rem;
    border-bottom: 1px solid var(--color-border);
  }
  .toc-link {
    background: none;
    border: none;
    text-align: left;
    padding: .3rem .5rem;
    border-radius: var(--radius-sm);
    cursor: pointer;
    color: var(--color-text-muted);
    font-size: .78rem;
    transition: background .12s, color .12s;
    line-height: 1.3;
  }
  .toc-link:hover  { background: var(--color-bg); color: var(--color-text); }
  .toc-link.active { background: #DEEBFF; color: var(--color-primary); font-weight: 600; }

  /* ── Content ── */
  .guide-content { min-width: 0; }
  .guide-section  { padding-bottom: .5rem; }

  .section-badge {
    display: inline-block;
    font-size: .68rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: .1em;
    color: var(--color-primary);
    background: #DEEBFF;
    padding: .15rem .5rem;
    border-radius: 999px;
    margin-bottom: .75rem;
  }

  h1 { font-size: 2rem; font-weight: 800; margin-bottom: .5rem; }
  h2 { font-size: 1.4rem; font-weight: 700; margin-bottom: .75rem; scroll-margin-top: 1.5rem; }
  h3 { font-size: 1rem; font-weight: 700; margin-bottom: .5rem; }

  .lead { font-size: 1rem; color: var(--color-text-muted); line-height: 1.6; margin-bottom: 1.25rem; }

  .section-divider { height: 1px; background: var(--color-border); margin: 2rem 0; }

  /* ── Info grid ── */
  .info-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: .75rem;
    margin-bottom: .5rem;
  }
  .info-card {
    display: flex; gap: .75rem; align-items: flex-start;
    padding: .9rem 1rem; background: var(--color-surface);
    border: 1px solid var(--color-border); border-radius: var(--radius-lg);
    font-size: .85rem; line-height: 1.5;
  }
  .info-icon { font-size: 1.4rem; flex-shrink: 0; }
  .next-event { display: block; font-weight: 600; font-size: .82rem; }

  /* ── Role cards ── */
  .role-card {
    border-left: 4px solid var(--color-border);
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-left-width: 4px;
    border-radius: var(--radius-lg);
    padding: 1.1rem 1.25rem;
    margin-bottom: .9rem;
  }
  .role-header {
    display: flex; justify-content: space-between; align-items: flex-start;
    gap: .75rem; margin-bottom: .9rem; flex-wrap: wrap;
  }
  .role-title { font-size: 1.05rem; font-weight: 700; margin: 0; }
  .role-time  { font-size: .75rem; color: var(--color-text-muted); }
  .role-current { display: flex; align-items: center; gap: .6rem; }
  .role-avatar {
    width: 36px; height: 36px; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: .8rem; font-weight: 800; color: white; flex-shrink: 0;
  }
  .role-person { font-size: .85rem; font-weight: 600; }
  .role-term   { font-size: .7rem; color: var(--color-text-muted); }
  .role-vacant { font-size: .82rem; color: var(--color-coral); font-weight: 600; }

  .role-body {
    display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;
  }
  @media (max-width: 700px) { .role-body { grid-template-columns: 1fr; } }

  .role-col-head { font-size: .7rem; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; color: var(--color-text-muted); margin-bottom: .4rem; }
  .role-list { padding-left: 1.1rem; margin: 0; font-size: .82rem; line-height: 1.6; }

  /* ── Calendar ── */
  .calendar-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: .75rem;
  }
  .month-card {
    background: var(--color-surface);
    border: 1px solid var(--color-border);
    border-top: 3px solid;
    border-radius: var(--radius-lg);
    padding: .9rem 1rem;
  }
  .month-name { font-weight: 800; font-size: .85rem; text-transform: uppercase; letter-spacing: .05em; margin-bottom: .5rem; }
  .month-list { padding-left: 1rem; margin: 0; font-size: .8rem; line-height: 1.7; color: var(--color-text-muted); }
  .month-list li::marker { color: var(--color-border); }

  /* ── Programs ── */
  .program-card { margin-bottom: .75rem; }
  .program-header { display: flex; align-items: flex-start; gap: .9rem; flex-wrap: wrap; }
  .program-icon { font-size: 1.8rem; flex-shrink: 0; }
  .program-meta { flex: 1; min-width: 0; }
  .program-name { margin: 0 0 .25rem; font-size: 1rem; }
  .program-details { display: flex; flex-wrap: wrap; gap: .5rem .9rem; font-size: .75rem; color: var(--color-text-muted); }
  .program-link { align-self: flex-start; white-space: nowrap; }

  .program-details-block { margin-top: .75rem; }
  .program-summary { cursor: pointer; font-size: .85rem; font-weight: 600; color: var(--color-primary-lt); padding: .3rem 0; }
  .program-steps { padding-left: 1.25rem; margin: .5rem 0; font-size: .82rem; line-height: 1.7; }
  .program-tip {
    font-size: .8rem; background: #FFFAE6; color: #974F0C;
    padding: .5rem .75rem; border-radius: var(--radius); margin-top: .5rem;
  }

  /* ── Guide tip ── */
  .guide-tip {
    background: #DEEBFF; color: #0052CC;
    padding: .75rem 1rem; border-radius: var(--radius);
    font-size: .83rem; line-height: 1.5; margin-top: 1rem;
  }

  /* ── Tables ── */
  .guide-table {
    width: 100%; border-collapse: collapse;
    font-size: .82rem; margin-bottom: .5rem;
  }
  .guide-table th {
    text-align: left; padding: .4rem .6rem;
    background: var(--color-bg); font-size: .7rem;
    text-transform: uppercase; letter-spacing: .05em;
    color: var(--color-text-muted); border-bottom: 2px solid var(--color-border);
  }
  .guide-table td { padding: .4rem .6rem; border-bottom: 1px solid var(--color-border); vertical-align: top; }
  .guide-table tr:last-child td { border-bottom: none; }
  .guide-table .num  { text-align: right; font-variant-numeric: tabular-nums; }
  .guide-table .bold { font-weight: 700; }
  .guide-table .total-row td { font-weight: 800; border-top: 2px solid var(--color-text); }
  .table-note { font-size: .75rem; color: var(--color-text-muted); }

  .systems-table td:first-child { white-space: nowrap; }

  /* ── Two-col ── */
  .two-col {
    display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem;
  }
  @media (max-width: 700px) { .two-col { grid-template-columns: 1fr; } }
  .guide-list { padding-left: 1.1rem; margin: 0; font-size: .85rem; line-height: 1.7; }
  .guide-list li { margin-bottom: .35rem; }

  /* ── Tool cards ── */
  .tool-cards {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(220px,1fr)); gap: .75rem;
  }
  .tool-card {
    background: var(--color-surface); border: 1px solid var(--color-border);
    border-radius: var(--radius-lg); padding: 1rem 1.1rem;
  }
  .tool-icon { font-size: 1.5rem; margin-bottom: .4rem; }
  .tool-card h3 { margin-bottom: .25rem; font-size: .95rem; }
  .tool-card p  { font-size: .8rem; color: var(--color-text-muted); margin-bottom: .4rem; }
  .tool-list { padding-left: 1rem; margin: 0; font-size: .78rem; line-height: 1.6; color: var(--color-text-muted); }
  .tool-list code { background: var(--color-bg); padding: .05rem .3rem; border-radius: 3px; font-size: .75rem; }

  /* ── Setup steps ── */
  .steps-block { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-lg); padding: 1.25rem 1.5rem; }
  .setup-steps { padding-left: 1.25rem; margin: .5rem 0 1rem; }
  .setup-steps li { margin-bottom: .75rem; font-size: .85rem; line-height: 1.6; }
  .setup-steps li ul { margin-top: .3rem; padding-left: 1.1rem; }
  .setup-steps li ul li { margin-bottom: .1rem; }
  .code-block {
    background: #1B2A3B; color: #A8E6CF;
    padding: .5rem .75rem; border-radius: var(--radius);
    font-size: .78rem; margin: .4rem 0; white-space: pre;
    overflow-x: auto; font-family: monospace;
  }

  /* ── Checklist ── */
  .checklist-card { margin-bottom: .75rem; }
  .checklist-title { margin-bottom: .75rem; }
  .checklist-items { display: flex; flex-direction: column; gap: .35rem; }
  .check-item {
    display: flex; align-items: flex-start; gap: .6rem;
    font-size: .85rem; cursor: pointer; text-transform: none;
    font-weight: 400; letter-spacing: 0; color: var(--color-text);
    flex-direction: row; /* override global label */
  }
  .check-box { margin-top: .15rem; flex-shrink: 0; width: 15px; height: 15px; cursor: pointer; }
  .check-item:has(.check-box:checked) span { text-decoration: line-through; color: var(--color-text-muted); }

  /* ── Lessons ── */
  .lessons-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
  @media (max-width: 700px) { .lessons-grid { grid-template-columns: 1fr; } }
  .lesson-card { background: var(--color-surface); border: 1px solid var(--color-border); border-radius: var(--radius-lg); padding: 1.1rem 1.25rem; }
  .lesson-card.worked { border-top: 3px solid var(--color-green); }
  .lesson-card.improve { border-top: 3px solid var(--color-gold); }
  .lesson-card.notes  { border-top: 3px solid var(--color-teal); }
  .lesson-list { padding-left: 1.1rem; margin: 0; font-size: .82rem; line-height: 1.7; }
  .lesson-list li { margin-bottom: .35rem; }
</style>
