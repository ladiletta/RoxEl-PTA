<script>
  /**
   * ContactForm — the public way to reach the PTA.
   *
   * Posts to Netlify Forms. No email address appears anywhere in this
   * component, the bundle, or the rendered HTML — see src/lib/contact.js.
   *
   * Netlify discovers forms by parsing the deployed HTML, and this form is
   * rendered by Svelte at runtime, so it can't be seen at deploy time. The
   * hidden twin in index.html is what registers the form; this posts to it by
   * name. Keep the two field lists in step.
   */
  import {
    FORM_NAME, HONEYPOT_FIELD, CONTACT_TOPICS, DEFAULT_TOPIC,
    encodeFormBody, validate,
  } from '$lib/contact.js'

  /** Preselect a topic (About's committee cards deep-link in with one). */
  export let topic = DEFAULT_TOPIC
  export let about = ''

  let name = ''
  let email = ''
  let message = ''
  let botField = ''            // honeypot — humans never see or fill this
  let errors = {}
  let state = 'idle'           // idle | sending | sent | error

  async function submit() {
    errors = validate({ name, email, message })
    if (Object.keys(errors).length) return

    state = 'sending'
    try {
      const response = await fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: encodeFormBody({
          'form-name': FORM_NAME,
          [HONEYPOT_FIELD]: botField,
          topic, about, name, email, message,
        }),
      })
      // Netlify only accepts these on a real deploy; locally this 404s, which
      // is expected — see README → Contact form.
      state = response.ok ? 'sent' : 'error'
    } catch {
      state = 'error'
    }
  }
</script>

{#if state === 'sent'}
  <div class="info-callout" role="status">
    <strong>Thank you — your message is on its way.</strong><br />
    A board member will follow up by email. If it's urgent, the school office
    can also pass a message along.
  </div>
{:else}
  <form class="contact-form" on:submit|preventDefault={submit}>
    <p class="form-intro">
      Send the board a note. Pick what it's about and it'll reach the right
      person — you don't need to know who currently holds the role.
    </p>

    <label>
      What's this about?
      <select bind:value={topic}>
        {#each CONTACT_TOPICS as t (t.key)}
          <option value={t.key}>{t.label}</option>
        {/each}
      </select>
    </label>

    {#if topic === 'committee'}
      <label>
        Which committee?
        <input type="text" bind:value={about} placeholder="e.g. Garden Club" />
      </label>
    {/if}

    <label>
      Your name
      <input type="text" bind:value={name} autocomplete="name"
             aria-invalid={!!errors.name} />
      {#if errors.name}<span class="field-error">{errors.name}</span>{/if}
    </label>

    <label>
      Your email
      <input type="email" bind:value={email} autocomplete="email"
             aria-invalid={!!errors.email} />
      {#if errors.email}<span class="field-error">{errors.email}</span>{/if}
    </label>

    <label>
      Message
      <textarea rows="5" bind:value={message} aria-invalid={!!errors.message}
      ></textarea>
      {#if errors.message}<span class="field-error">{errors.message}</span>{/if}
    </label>

    <!-- Honeypot: visually hidden and off the tab order. Bots fill it, people can't. -->
    <p class="hp" aria-hidden="true">
      <label>Leave this field empty
        <input tabindex="-1" autocomplete="off" bind:value={botField} />
      </label>
    </p>

    <button class="btn btn-primary" type="submit" disabled={state === 'sending'}>
      {state === 'sending' ? 'Sending…' : 'Send message'}
    </button>

    {#if state === 'error'}
      <div class="field-error" role="alert">
        That didn't go through. Please try again in a moment — or reach the PTA
        through the school office if it keeps failing.
      </div>
    {/if}
  </form>
{/if}

<style>
  .contact-form { display: grid; gap: var(--space-md); max-width: 32rem; }
  .form-intro { margin: 0; color: var(--color-text-muted); font-size: 0.9rem; }
  .contact-form label { display: grid; gap: 4px; font-weight: 600; font-size: 0.85rem; }
  .contact-form input,
  .contact-form select,
  .contact-form textarea {
    font: inherit;
    font-weight: 400;
    padding: 0.55rem 0.7rem;
    border: 1px solid var(--color-border);
    border-radius: 6px;
    background: var(--color-surface, #fff);
    color: inherit;
    width: 100%;
  }
  .contact-form textarea { resize: vertical; }
  .contact-form [aria-invalid="true"] { border-color: #d64545; }
  .field-error { color: #d64545; font-weight: 400; font-size: 0.8rem; }
  .contact-form button { justify-self: start; }
  /* Off-screen rather than display:none — some bots skip hidden inputs. */
  .hp { position: absolute; left: -5000px; width: 1px; height: 1px; overflow: hidden; }
</style>
