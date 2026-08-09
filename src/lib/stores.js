/**
 * stores.js — localStorage-backed Svelte stores for the PTA Hub.
 * Data persists across page refreshes; no backend required.
 */
import { writable } from 'svelte/store'

function persist(key, initial) {
  const stored = localStorage.getItem(key)
  const data   = stored ? JSON.parse(stored) : initial
  const store  = writable(data)
  store.subscribe(value => localStorage.setItem(key, JSON.stringify(value)))
  return store
}

// ──────────────────────────────────────────────
// PROJECTS — committees, fundraisers, initiatives
// ──────────────────────────────────────────────
export const projects = persist('pta_projects', [
  {
    id: 1, title: 'Read-a-Thon 2026-27',
    category: 'Fundraising', status: 'Planning',
    lead: 'TBD', dueDate: '2026-10-28', priority: 'High',
    budget: 15000, spent: 0,
    description: 'Primary annual fundraiser. Space theme proposed. Goal: $15k+. GiveBacks platform. Stretch goal bonus event at $18k.',
    tags: ['fundraising', 'fall'],
  },
  {
    id: 2, title: 'Tiger 5K — Roxboro Rep',
    category: 'Events', status: 'Active',
    lead: 'TBD', dueDate: '2026-05-16', priority: 'High',
    budget: 1200, spent: 0,
    description: 'District-wide 5K. Roxboro needs one rep on the planning committee (~5-6 meetings starting Jan). Historically ~$2,000/school.',
    tags: ['district', 'spring', 'fundraising'],
  },
  {
    id: 3, title: 'Teacher Appreciation Week',
    category: 'Teacher Support', status: 'Planning',
    lead: 'VACANT — recruit by Feb', dueDate: '2026-05-08', priority: 'High',
    budget: 1500, spent: 0,
    description: 'Full week of daily appreciation for all teachers and staff. Chair was vacant in 2025-26 — recruit early.',
    tags: ['staff', 'spring'],
  },
  {
    id: 4, title: 'Multicultural Night 2026',
    category: 'Events', status: 'Complete',
    lead: 'Jen Holland', dueDate: '2026-03-04', priority: 'High',
    budget: 2000, spent: 868,
    description: 'Annual celebration of school diversity. Also Kindergarten Info Night. Drum performer, cultural tables, book fair co-located.',
    tags: ['community', 'spring'],
  },
  {
    id: 5, title: 'Scholastic Book Fair 2026',
    category: 'Fundraising', status: 'Planning',
    lead: 'TBD', dueDate: '2026-10-09', priority: 'Medium',
    budget: 1500, spent: 0,
    description: 'Proposed dates Oct 5-9, 2026. Contact person needed. Register at scholastic.com/bookfairs. Co-locate with a family event.',
    tags: ['fundraising', 'fall'],
  },
  {
    id: 6, title: 'Garden Club — Annual Planning',
    category: 'Enrichment', status: 'Active',
    lead: 'Brandy Hudelson', dueDate: '2026-06-01', priority: 'Medium',
    budget: 2250, spent: 1290,
    description: 'Three sessions (fall/winter/spring). Junior Garden Club fills immediately. Produce donated to families and Heights Emergency Food Center.',
    tags: ['enrichment', 'ongoing'],
  },
  {
    id: 7, title: 'After-School Enrichment Programs',
    category: 'Enrichment', status: 'Active',
    lead: 'VP', dueDate: '2026-06-01', priority: 'Medium',
    budget: 1500, spent: 362,
    description: 'Scholarships for ArtHouse, Swoosh, Wizbang Circus, etc. Vendors schedule independently; PTA funds need-based scholarships.',
    tags: ['enrichment', 'ongoing'],
  },
  {
    id: 8, title: 'Teacher Gift Drive 2026',
    category: 'Teacher Support', status: 'Planning',
    lead: 'TBD', dueDate: '2026-12-19', priority: 'Medium',
    budget: 2000, spent: 0,
    description: 'Holiday gift cards for all staff. Collect via GiveBacks QR code. Announce QR at Halloween party. Distribute with checklist.',
    tags: ['staff', 'winter'],
  },
  {
    id: 9, title: 'Sweetheart Dance',
    category: 'Events', status: 'Complete',
    lead: 'Tiniya Shepherd', dueDate: '2026-02-12', priority: 'Low',
    budget: 650, spent: 556,
    description: 'Barbie/Ken theme 2026. Chipotle catering, balloon drop, garden craft activity. Well attended.',
    tags: ['community', 'winter'],
  },
  {
    id: 10, title: '5th Grade Trip & Ceremony',
    category: 'Events', status: 'Active',
    lead: 'TBD', dueDate: '2026-05-30', priority: 'Medium',
    budget: 1800, spent: 52,
    description: 'Fun N Stuff deposit paid Jan 2026 ($51.63). Book venue early. Coordinate T-shirts ($500 budget).',
    tags: ['5th grade', 'spring'],
  },
  {
    id: 11, title: 'Diversity Committee Programs',
    category: 'Community', status: 'Active',
    lead: 'Tiniya Shepherd', dueDate: '2026-06-01', priority: 'Medium',
    budget: 500, spent: 552,
    description: 'Ongoing: food pantry (Door 3, Fridays), UnShop clothing donations, community meals, Book Club. Slight budget overage acceptable.',
    tags: ['community', 'ongoing'],
  },
  {
    id: 12, title: 'Nominating Committee — 2026-27 Elections',
    category: 'Governance', status: 'Planning',
    lead: 'President', dueDate: '2026-05-14', priority: 'High',
    budget: 0, spent: 0,
    description: 'Form committee of 3-5 members at March meeting. Present full candidate slate 1 week before May election. Committee members are NOT themselves nominees.',
    tags: ['governance', 'spring'],
  },
])

// ──────────────────────────────────────────────
// DOCUMENTS — archive and reference files
// ──────────────────────────────────────────────
export const documents = persist('pta_documents', [
  {
    id: 1, title: 'Budget vs. Actuals — March 2026',
    category: 'Budget & Finance', date: '2026-03-09',
    url: 'archive/202526 budget_Mar26 Report.pdf',
    notes: 'Jan–Mar 2026 transactions. Bank balance $24,816. Income $26,012 vs $24,540 budget.',
    year: '2025-26',
  },
  {
    id: 2, title: 'Budget vs. Actuals — November 2025',
    category: 'Budget & Finance', date: '2025-11-09',
    url: 'archive/202526 budget_Nov2025 update.pdf',
    notes: 'July–Nov 2025 YTD. Bank balance $15,412. Read-a-Thon underway.',
    year: '2025-26',
  },
  {
    id: 3, title: 'Proposed Budget — 2025-26',
    category: 'Budget & Finance', date: '2025-09-01',
    url: 'archive/2025_26 RoxEl PTA budget_proposed.pdf',
    notes: 'Approved at September 2025 meeting. Total income $24,540 / expenses $32,965. Draws on bank balance.',
    year: '2025-26',
  },
  {
    id: 4, title: 'Meeting Minutes — September 11, 2025',
    category: 'Minutes', date: '2025-09-11',
    url: 'archive/Meeting Minutes for 2025-09-11.docx',
    notes: 'Budget approved. Read-a-Thon $15k target set. Principal: chronic absenteeism concern.',
    year: '2025-26',
  },
  {
    id: 5, title: 'Meeting Minutes — November 13, 2025',
    category: 'Minutes', date: '2025-11-13',
    url: 'archive/Meeting Minutes for 2025-11-13.docx',
    notes: 'Read-a-Thon at $6,276. Holiday Gift Drive. Community Meal $850 approved. Garden Club update.',
    year: '2025-26',
  },
  {
    id: 6, title: 'Meeting Minutes — January 13, 2026',
    category: 'Minutes', date: '2026-01-13',
    url: 'archive/Meeting Minutes for 2026-01-13.docx',
    notes: 'Emily Fox (VP) and Matt Schoenberg (Council Delegate) elected. Sweetheart Dance, MCN, Black History Month approved. Principal retiring.',
    year: '2025-26',
  },
  {
    id: 7, title: 'PTA Letterhead — 2026',
    category: 'Forms', date: '2026-01-01',
    url: 'archive/2026 PTA Letterhead.docx',
    notes: 'Official donation acknowledgment letter. EIN: 34-6559674.',
    year: '2025-26',
  },
  {
    id: 8, title: 'Tax Exempt Certificate 2025',
    category: 'Legal & Compliance', date: '2025-01-01',
    url: 'archive/Tax Exempt Certificate 2025.pdf',
    notes: '501(c)(3) tax exempt certificate. Renew annually. Present to vendors for tax-exempt purchases.',
    year: '2025-26',
  },
  {
    id: 9, title: 'Run @ Recess Club Sign-Up Responses',
    category: 'Sign-Ups & Rosters', date: '2026-04-14',
    url: 'archive/RoxEl Run @ Recess Club — Sign-Up (Responses).xlsx',
    notes: 'Google Form responses. 4 students enrolled. Friday lunch recess. Tiger 5K interest tracked.',
    year: '2025-26',
  },
  {
    id: 10, title: 'Executive Transition Guide (Interactive)',
    category: 'Governance', date: '2026-05-25',
    url: '/guide',
    notes: 'Live web guide: roles, programs playbook, annual calendar, handoff checklist, Google setup, deploy instructions. Pulls live board data.',
    year: '2025-26',
  },
])

// ──────────────────────────────────────────────
// EVENTS — annual calendar
// ──────────────────────────────────────────────
// Key bumped to pta_events_2627 so the official calendar loads fresh.
export const events = persist('pta_events_2627', [

  // ════════════════════════════════════════
  // FALL 2026
  // ════════════════════════════════════════
  {
    id: 1,
    title: 'Supply Drop Off & Popsicles on the Playground',
    date: '2026-08-14', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Classrooms & Playground',
    budget: 0,
    description: '2:00–3:00 pm. Families drop off supplies and kids get popsicles on the playground.',
    recurring: true,
  },
  {
    id: 2,
    title: 'Coffee & Conversation with Principal Zapotechne',
    date: '2026-08-19', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'Administration', location: 'Gazebo',
    budget: 0,
    description: '9:00 am. Informal meet-and-greet with the principal before school starts.',
    recurring: false,
  },
  {
    id: 3,
    title: 'Curriculum Night & Welcome Back Cookout',
    date: '2026-08-25', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'President', location: 'Classrooms & Playground',
    budget: 1500,
    description: '5:30–7:30 pm. Classroom sessions at 5:30 & 6:00, then cookout on the playground for all families.',
    recurring: true,
  },
  {
    id: 4,
    title: 'General PTA Meeting — September',
    date: '2026-09-10', endDate: null,
    category: 'Governance', status: 'Confirmed',
    lead: 'President', location: 'Media Center + online',
    budget: 0,
    description: '6:30–7:45 pm.',
    recurring: true,
  },
  {
    id: 5,
    title: 'Doughnuts with Grown Ups',
    date: '2026-09-17', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Playground',
    budget: 350,
    description: '8:30–9:15 am. Morning donut event on the playground before school. Easy to run with 1–2 volunteers.',
    recurring: true,
  },
  {
    id: 6,
    title: 'CHUH Homecoming Parade',
    date: '2026-09-25', endDate: null,
    category: 'Community', status: 'Planning',
    lead: 'TBD', location: 'Scarborough Rd near Fairfax School',
    budget: 0,
    description: '⚠ Date TBD — placeholder is late September. Lineup 4:30 pm; parade 5:00 pm.',
    recurring: false,
  },
  {
    id: 7,
    title: 'Read-A-Thon',
    date: '2026-10-02', endDate: '2026-10-16',
    category: 'Fundraising', status: 'Confirmed',
    lead: 'TBD', location: 'School-wide',
    budget: 2400,
    description: 'Kick-off Oct 2 (school day). Closing event Oct 16 (school day). GiveBacks platform. Goal: $15,000+.',
    recurring: true,
  },
  {
    id: 8,
    title: 'Literacy Night',
    date: '2026-10-08', endDate: null,
    category: 'Enrichment', status: 'Confirmed',
    lead: 'TBD', location: 'Roxboro Elementary',
    budget: 1000,
    description: '6:00–7:30 pm. Family literacy event.',
    recurring: true,
  },
  {
    id: 9,
    title: 'Teacher/Staff Appreciation Lunch',
    date: '2026-10-22', endDate: null,
    category: 'Teacher Support', status: 'Confirmed',
    lead: 'TBD', location: 'Teacher/Staff Lounge',
    budget: 300,
    description: 'Lunchtime (set up in the morning). Potluck-style — use SignUpGenius for food contributions.',
    recurring: true,
  },
  {
    id: 10,
    title: 'Halloween Costume Party',
    date: '2026-10-29', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Playground',
    budget: 650,
    description: '5:30–7:00 pm. Halloween celebration for all families.',
    recurring: true,
  },
  {
    id: 11,
    title: 'General PTA Meeting — November',
    date: '2026-11-12', endDate: null,
    category: 'Governance', status: 'Confirmed',
    lead: 'President', location: 'Media Center + online',
    budget: 0,
    description: '6:30–7:45 pm.',
    recurring: true,
  },
  {
    id: 12,
    title: 'Holiday Fundraiser — Teacher/Staff Gifts',
    date: '2026-11-24', endDate: '2026-12-15',
    category: 'Teacher Support', status: 'Confirmed',
    lead: 'TBD', location: 'Online (GiveBacks)',
    budget: 2000,
    description: 'Nov 24–Dec 15. Holiday gift cards for all staff. Collect via GiveBacks QR code. Distribute before winter break.',
    recurring: true,
  },
  {
    id: 13,
    title: 'K–1 Game Night',
    date: '2026-12-03', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Auditorium',
    budget: 100,
    description: '5:30–7:00 pm. Potluck-style game night for Kindergarten and 1st grade families.',
    recurring: false,
  },

  // ════════════════════════════════════════
  // SPRING 2027
  // ════════════════════════════════════════
  {
    id: 14,
    title: 'General PTA Meeting — January',
    date: '2027-01-14', endDate: null,
    category: 'Governance', status: 'Confirmed',
    lead: 'President', location: 'Media Center + online',
    budget: 0,
    description: '6:30–7:45 pm.',
    recurring: true,
  },
  {
    id: 15,
    title: 'Black History Month Events',
    date: '2027-02-01', endDate: '2027-02-28',
    category: 'Enrichment', status: 'Planning',
    lead: 'Diversity Committee', location: 'Roxboro Elementary (during school day)',
    budget: 600,
    description: 'School-day assemblies throughout February. Cleveland Association of Black Storytellers. Book early — split K–2 / 3–5 sessions.',
    recurring: true,
  },
  {
    id: 16,
    title: 'Sweetheart Dance',
    date: '2027-02-11', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Gym',
    budget: 650,
    description: '6:00–7:30 pm. Valentine\'s dance. Themed décor, music, and catering.',
    recurring: true,
  },
  {
    id: 17,
    title: 'Scholastic Book Fair',
    date: '2027-03-02', endDate: '2027-03-06',
    category: 'Fundraising', status: 'Confirmed',
    lead: 'TBD', location: 'Media Center',
    budget: 1500,
    description: 'Mar 2–6 during school day. Register at scholastic.com/bookfairs. Co-located with Multicultural Night (Mar 4).',
    recurring: true,
  },
  {
    id: 18,
    title: 'Multicultural Night & Kindergarten Info Night',
    date: '2027-03-04', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Roxboro Elementary',
    budget: 2000,
    description: '6:00–7:30 pm. Annual diversity celebration. Kindergarten Info Night runs simultaneously in K classrooms (6:00–7:00 pm). Book Fair co-located all week.',
    recurring: true,
  },
  {
    id: 19,
    title: 'General PTA Meeting — March',
    date: '2027-03-11', endDate: null,
    category: 'Governance', status: 'Confirmed',
    lead: 'President', location: 'Media Center + online',
    budget: 0,
    description: '6:30–7:45 pm.',
    recurring: true,
  },
  {
    id: 20,
    title: 'Teacher/Staff Appreciation Lunch',
    date: '2027-03-18', endDate: null,
    category: 'Teacher Support', status: 'Confirmed',
    lead: 'TBD', location: 'Teacher/Staff Lounge',
    budget: 300,
    description: 'Lunchtime (set up in morning). During parent-teacher conference week. SignUpGenius for food contributions.',
    recurring: true,
  },
  {
    id: 21,
    title: 'Earth Day Celebration',
    date: '2027-04-22', endDate: null,
    category: 'Enrichment', status: 'Planning',
    lead: 'TBD', location: 'TBD',
    budget: 0,
    description: 'Format and time TBD. Coordinate with Garden Club.',
    recurring: false,
  },
  {
    id: 22,
    title: 'Teacher/Staff Appreciation Week',
    date: '2027-05-03', endDate: '2027-05-07',
    category: 'Teacher Support', status: 'Planning',
    lead: 'RECRUIT EARLY', location: 'Teacher/Staff Lounge',
    budget: 1500,
    description: 'May 3–7. Full week of daily appreciation for all teachers and staff. Chair was vacant in 2025-26 — recruit by February.',
    recurring: true,
  },
  {
    id: 23,
    title: 'Tiger 5K',
    date: '2027-05-15', endDate: null,
    category: 'Fundraising', status: 'Planning',
    lead: 'TBD (need district rep)', location: 'Heights High School',
    budget: 1200,
    description: '⚠ Date TBD — placeholder is mid-May. District-wide 5K. Roxboro rep joins planning committee in January (~$2,000/school).',
    recurring: true,
  },
  {
    id: 24,
    title: 'General PTA Meeting — May (Elections)',
    date: '2027-05-20', endDate: null,
    category: 'Governance', status: 'Confirmed',
    lead: 'Nominating Committee', location: 'Media Center + online',
    budget: 0,
    description: '6:30–7:45 pm. Annual elections. Present full candidate slate 1 week prior. Three-year term limit applies.',
    recurring: true,
  },
  {
    id: 25,
    title: '5th Grade "Fun Day"',
    date: '2027-05-25', endDate: null,
    category: 'Events', status: 'Confirmed',
    lead: 'TBD', location: 'Roxboro Elementary',
    budget: 0,
    description: 'During school day. End-of-year celebration for 5th graders.',
    recurring: true,
  },
  {
    id: 26,
    title: '5th Grade Promotion Ceremony',
    date: '2027-05-26', endDate: null,
    category: 'Events', status: 'Confirmed',
    lead: 'TBD', location: 'Auditorium & Media Center',
    budget: 1800,
    description: '10:00–11:00 am. Ceremony for graduating 5th graders. Includes T-shirts (~$500 budget).',
    recurring: true,
  },
  {
    id: 27,
    title: 'Lunch on the Lawn',
    date: '2027-05-27', endDate: null,
    category: 'Community', status: 'Confirmed',
    lead: 'TBD', location: 'Playground',
    budget: 0,
    description: '11:00 am–1:30 pm. End-of-year whole-school celebration on the playground.',
    recurring: false,
  },
])

// ──────────────────────────────────────────────
// COMMITTEES — editable list with active/archived status
// ──────────────────────────────────────────────
export const committees = persist('pta_committees', [
  { id: 1,  name: 'Executive Board',      active: true,
    description: 'The elected officers who run PTA business day to day. See Executive Board Roles above — join by running in the May elections.' },
  { id: 2,  name: 'Garden Club',          active: true,
    description: 'Maintains and grows the school garden, organizes planting days, and connects garden time to classroom learning.' },
  { id: 3,  name: 'Diversity & Community',active: true,
    description: 'Plans multicultural and inclusion-focused events and builds connections between Roxboro families and the wider community.' },
  { id: 4,  name: 'Fundraising',          active: true,
    description: 'Plans and runs the PTA’s major fundraisers — Read-a-Thon, Tiger 5K, and more — that fund enrichment, teacher support, and family events.' },
  { id: 5,  name: 'Events',               active: true,
    description: 'Organizes family and school-wide events like Multicultural Night and other on-campus gatherings, start to finish.' },
  { id: 6,  name: 'Enrichment',           active: true,
    description: 'Brings in assemblies, workshops, and after-school programs that supplement what happens in the classroom.' },
  { id: 7,  name: 'Teacher Support',      active: true,
    description: 'Coordinates teacher appreciation, classroom wish-list fulfillment, and staff support throughout the school year.' },
  { id: 8,  name: 'Communications',       active: true,
    description: 'Manages newsletters, social media, and the website/calendar so families always know what’s coming up.' },
])

// ──────────────────────────────────────────────
// OFFICER ROLES — the 7 bylaws-defined Executive Board positions.
// Used by the public About page; committee names above are the standing
// committees, kept separate from these elected offices.
// ──────────────────────────────────────────────
export const officerRoles = [
  { role: 'President',
    description: 'Presides at all meetings, serves as the PTA’s primary spokesperson, and coordinates the Executive Board. Ex-officio member of every committee except the Nominating Committee — bylaws bar a sitting President from serving on that one.' },
  { role: 'Vice President',
    description: 'Steps in for the President when needed and usually owns a specific portfolio (fundraising, programs, etc.). Bylaws allow up to two Vice Presidents.' },
  { role: 'Recording Secretary',
    description: 'Records and distributes minutes for every general membership and Governing Board meeting, and keeps the PTA’s official meeting record.' },
  { role: 'Communications Secretary',
    description: 'Owns PTA-wide communications — newsletters, flyers, website and social updates — so families always know what’s happening.' },
  { role: 'Treasurer',
    description: 'Manages the PTA’s bank accounts, tracks budget vs. actuals, and reports the financial status at every meeting.' },
  { role: 'PTA Council Delegate',
    description: 'Represents Roxboro at Cleveland Heights-University Heights (CHUH) Council PTA meetings and relays council-level updates back to the board.' },
]

// ──────────────────────────────────────────────
// MEMBERS — board and committee directory
// Key bumped to pta_members_2627 to pick up new serviceHistory schema.
// ──────────────────────────────────────────────
export const members = persist('pta_members_2627', [
  {
    id: 1, firstName: 'Naomi', lastName: 'Dinga',
    role: 'Past President', committee: 'Alumni',
    email: '', phone: '', termYear: 0,
    notes: 'Served as President 2025-26. Strong facilitator. Not continuing in an executive role.',
    serviceHistory: [
      { year: '2025-26', role: 'President', committee: 'Executive Board', current: false },
    ],
  },
  {
    id: 2, firstName: 'Emily', lastName: 'Fox',
    role: 'Vice President', committee: 'Executive Board',
    email: '', phone: '', termYear: 2,
    notes: 'Elected VP Jan 2026 (mid-year). Continuing as VP 2026-27.',
    serviceHistory: [
      { year: '2025-26', role: 'Vice President', committee: 'Executive Board', current: false },
      { year: '2026-27', role: 'Vice President', committee: 'Executive Board', current: true },
    ],
  },
  {
    id: 3, firstName: 'Ashley', lastName: 'Sparks',
    role: 'Treasurer', committee: 'Executive Board',
    email: '', phone: '', termYear: 2,
    notes: 'Uses Quicken for accounting. GiveBacks admin. Continuing as Treasurer.',
    serviceHistory: [
      { year: '2025-26', role: 'Treasurer', committee: 'Executive Board', current: false },
      { year: '2026-27', role: 'Treasurer', committee: 'Executive Board', current: true },
    ],
  },
  {
    id: 4, firstName: 'Eric', lastName: 'Steigenwald',
    role: 'Communications Secretary', committee: 'Executive Board',
    email: '', phone: '', termYear: 2,
    notes: 'Handles newsletters, email blasts, promotions. Continuing as Communications Secretary.',
    serviceHistory: [
      { year: '2025-26', role: 'Communications Secretary', committee: 'Executive Board', current: false },
      { year: '2026-27', role: 'Communications Secretary', committee: 'Executive Board', current: true },
    ],
  },
  {
    id: 5, firstName: 'Laura', lastName: 'Adiletta',
    role: 'President', committee: 'Executive Board',
    email: '', phone: '', termYear: 1,
    notes: 'Recording Secretary 2025-26. Moving to President 2026-27. Maintains document archive and built this ops hub.',
    serviceHistory: [
      { year: '2025-26', role: 'Recording Secretary', committee: 'Executive Board', current: false },
      { year: '2026-27', role: 'President', committee: 'Executive Board', current: true },
    ],
  },
  {
    id: 6, firstName: 'Matt', lastName: 'Schoenberg',
    role: 'PTA Council Delegate', committee: 'Executive Board',
    email: '', phone: '', termYear: 2,
    notes: 'Elected delegate Jan 2026. Monthly Tuesday district council meetings.',
    serviceHistory: [
      { year: '2025-26', role: 'PTA Council Delegate', committee: 'Executive Board', current: false },
      { year: '2026-27', role: 'PTA Council Delegate', committee: 'Executive Board', current: true },
    ],
  },
  {
    id: 7, firstName: 'Brandy', lastName: 'Hudelson',
    role: 'Garden Club Lead', committee: 'Garden Club',
    email: '', phone: '', termYear: 0,
    notes: 'Manages all three sessions. Strong organizer. Handles supply purchasing.',
    serviceHistory: [
      { year: '2025-26', role: 'Garden Club Lead', committee: 'Garden Club', current: false },
      { year: '2026-27', role: 'Garden Club Lead', committee: 'Garden Club', current: true },
    ],
  },
  {
    id: 8, firstName: 'Tiniya', lastName: 'Shepherd',
    role: 'Diversity Committee Lead', committee: 'Community',
    email: '', phone: '', termYear: 0,
    notes: 'Leads UnShop, food pantry, community meals, Book Club, and Sweetheart Dance.',
    serviceHistory: [
      { year: '2025-26', role: 'Diversity Committee Lead', committee: 'Community', current: false },
      { year: '2026-27', role: 'Diversity Committee Lead', committee: 'Community', current: true },
    ],
  },
  {
    id: 9, firstName: 'Jen', lastName: 'Holland',
    role: 'Multicultural Night Chair', committee: 'Events',
    email: '', phone: '', termYear: 0,
    notes: 'Led MCN 2026. Also coordinated room parent budget for Coffey classroom.',
    serviceHistory: [
      { year: '2025-26', role: 'Multicultural Night Chair', committee: 'Events', current: false },
    ],
  },
])

// ──────────────────────────────────────────────
// BUDGET — line items and actuals
// ──────────────────────────────────────────────
export const budgetLines = persist('pta_budget', [
  // Income
  { id: 1, type: 'income', category: 'Fundraising', item: 'Read-a-Thon', budgeted: 15000, actual: 15800, year: '2025-26' },
  { id: 2, type: 'income', category: 'Fundraising', item: 'Book Sale', budgeted: 1500, actual: 2380, year: '2025-26' },
  { id: 3, type: 'income', category: 'Fundraising', item: 'Tiger 5K', budgeted: 1200, actual: 2000, year: '2025-26' },
  { id: 4, type: 'income', category: 'Gifts', item: 'Teacher & Staff Gifts (fundraised)', budgeted: 2000, actual: 2864, year: '2025-26' },
  { id: 5, type: 'income', category: 'Donations', item: 'Donations', budgeted: 0, actual: 1501, year: '2025-26' },
  { id: 6, type: 'income', category: 'Programs', item: 'Garden Club Tuition', budgeted: 1800, actual: 780, year: '2025-26' },
  { id: 7, type: 'income', category: 'Membership', item: 'PTA Dues', budgeted: 440, actual: 433, year: '2025-26' },
  { id: 8, type: 'income', category: 'Merchandise', item: 'Swag', budgeted: 1800, actual: 175, year: '2025-26' },
  { id: 9, type: 'income', category: 'Merchandise', item: 'Yearbooks', budgeted: 200, actual: 80, year: '2025-26' },
  // Expenses — Enrichment
  { id: 10, type: 'expense', category: 'Enrichment', item: 'Book Vending Machine', budgeted: 1500, actual: 1499, year: '2025-26' },
  { id: 11, type: 'expense', category: 'Enrichment', item: 'Garden Club Supplies', budgeted: 1800, actual: 1290, year: '2025-26' },
  { id: 12, type: 'expense', category: 'Enrichment', item: 'Read-a-Thon Expenses', budgeted: 2400, actual: 1916, year: '2025-26' },
  { id: 13, type: 'expense', category: 'Enrichment', item: 'After-School Scholarships', budgeted: 1500, actual: 770, year: '2025-26' },
  { id: 14, type: 'expense', category: 'Enrichment', item: 'Literacy Night', budgeted: 1000, actual: 723, year: '2025-26' },
  { id: 15, type: 'expense', category: 'Enrichment', item: 'Supplemental Assemblies', budgeted: 1000, actual: 300, year: '2025-26' },
  { id: 16, type: 'expense', category: 'Enrichment', item: 'Teacher Grants', budgeted: 2400, actual: 294, year: '2025-26' },
  { id: 17, type: 'expense', category: 'Enrichment', item: 'Diversity Committee', budgeted: 500, actual: 552, year: '2025-26' },
  { id: 18, type: 'expense', category: 'Enrichment', item: 'Village Tutoring', budgeted: 250, actual: 0, year: '2025-26' },
  // Expenses — Programs
  { id: 19, type: 'expense', category: 'Programs', item: 'Back-to-School Cookout', budgeted: 1500, actual: 1500, year: '2025-26' },
  { id: 20, type: 'expense', category: 'Programs', item: 'Book Sale Expenses', budgeted: 1500, actual: 2148, year: '2025-26' },
  { id: 21, type: 'expense', category: 'Programs', item: 'Multicultural Night', budgeted: 2000, actual: 868, year: '2025-26' },
  { id: 22, type: 'expense', category: 'Programs', item: 'Sweetheart Dance', budgeted: 650, actual: 556, year: '2025-26' },
  { id: 23, type: 'expense', category: 'Programs', item: 'Halloween / Fall Fest', budgeted: 650, actual: 175, year: '2025-26' },
  { id: 24, type: 'expense', category: 'Programs', item: 'Donuts with Grownups', budgeted: 350, actual: 326, year: '2025-26' },
  { id: 25, type: 'expense', category: 'Programs', item: 'Social Events', budgeted: 1250, actual: 834, year: '2025-26' },
  { id: 26, type: 'expense', category: 'Programs', item: 'Black History Month Assembly', budgeted: 500, actual: 300, year: '2025-26' },
  { id: 27, type: 'expense', category: 'Programs', item: '5th Grade Trip & Ceremony', budgeted: 1800, actual: 52, year: '2025-26' },
  { id: 28, type: 'expense', category: 'Programs', item: 'Swag', budgeted: 1500, actual: 820, year: '2025-26' },
  { id: 29, type: 'expense', category: 'Programs', item: 'Yearbooks', budgeted: 1300, actual: 598, year: '2025-26' },
  { id: 30, type: 'expense', category: 'Programs', item: 'Room Parent Budget', budgeted: 500, actual: 84, year: '2025-26' },
  // Expenses — Staff
  { id: 31, type: 'expense', category: 'Teacher & Staff', item: 'Holiday Gifts', budgeted: 2000, actual: 2864, year: '2025-26' },
  { id: 32, type: 'expense', category: 'Teacher & Staff', item: 'Teacher Appreciation Week', budgeted: 1500, actual: 0, year: '2025-26' },
  { id: 33, type: 'expense', category: 'Teacher & Staff', item: 'Teacher Appreciation (supplies)', budgeted: 500, actual: 622, year: '2025-26' },
  // Expenses — General
  { id: 34, type: 'expense', category: 'General', item: 'Ohio PTA Dues', budgeted: 300, actual: 338, year: '2025-26' },
  { id: 35, type: 'expense', category: 'General', item: 'Insurance', budgeted: 365, actual: 365, year: '2025-26' },
  { id: 36, type: 'expense', category: 'General', item: 'Quicken Subscription', budgeted: 75, actual: 78, year: '2025-26' },
  { id: 37, type: 'expense', category: 'General', item: 'Meeting Expenses', budgeted: 250, actual: 61, year: '2025-26' },
  { id: 38, type: 'expense', category: 'General', item: 'PTA Admin Expenses', budgeted: 1000, actual: 605, year: '2025-26' },
])

// ──────────────────────────────────────────────
// PUBLIC CONTACT INFO — shown on the public Contact page.
// Not persisted (same for every visitor, not per-browser hub state).
//
// NO EMAIL ADDRESS BELONGS HERE. Everything in this file is compiled into the
// public JavaScript bundle and is readable by anyone — see README → "What
// Actually Ships". Families reach the board through the Netlify contact form
// (src/lib/contact.js), which delivers to an inbox configured in the Netlify
// dashboard, so the site never has to know the address. `blam privacy` fails
// the build if an address sneaks back in.
//
// Same rule for the `email` / `phone` fields on members below: leave them
// empty. The board's own contact details belong in the PTA's Google Contacts
// or a Drive sheet, not in a public git repository.
// ──────────────────────────────────────────────
export const ptaContact = {
  phone: '',
  meetingSchedule: 'General meetings are held monthly during the school year — check the Calendar for the next date and location.',
}
