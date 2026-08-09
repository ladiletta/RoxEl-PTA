<script>
  /**
   * The sign-in screen ExecShell.svelte renders in place of the board hub
   * once real auth is configured (VITE_GOOGLE_CLIENT_ID set — see
   * src/lib/execAuth.js) and no valid session exists yet. Deliberately thin:
   * all the logic worth pinning (config check, verify call, session
   * read/write/expiry) lives in execAuth.js and is covered there — this
   * component is just Google Identity Services wiring + a friendly error
   * message, checked visually via `blam shots` per README's existing stance
   * that Svelte component tests are out of scope for now.
   */
  import { onMount, createEventDispatcher } from 'svelte'
  import { getClientId, verifyCredential, saveSession } from '$lib/execAuth.js'

  const dispatch = createEventDispatcher()

  let buttonEl
  let error = ''
  let loadFailed = false

  const REASON_MESSAGES = {
    not_authorized: "That Google account isn't on the board's sign-in list yet. Ask an officer to add it, or sign in with a different account.",
    invalid_token: "That sign-in couldn't be verified — please try again.",
    not_configured: 'Sign-in isn’t finished being set up. See README → Part E.',
    bad_request: 'Something went wrong sending that sign-in — please try again.',
  }

  function loadGisScript() {
    return new Promise((resolve, reject) => {
      if (window.google?.accounts?.id) return resolve()
      const existing = document.querySelector('script[data-gis]')
      if (existing) {
        existing.addEventListener('load', () => resolve())
        existing.addEventListener('error', () => reject(new Error('gis load failed')))
        return
      }
      const script = document.createElement('script')
      script.src = 'https://accounts.google.com/gsi/client'
      script.async = true
      script.defer = true
      script.dataset.gis = 'true'
      script.onload = () => resolve()
      script.onerror = () => reject(new Error('gis load failed'))
      document.head.appendChild(script)
    })
  }

  async function handleCredentialResponse(response) {
    error = ''
    let result
    try {
      result = await verifyCredential(response.credential)
    } catch {
      error = "Couldn't reach the sign-in check — check your connection and try again."
      return
    }
    if (result.ok) {
      saveSession({ email: result.email, exp: result.exp })
      dispatch('verified', { email: result.email })
    } else {
      error = REASON_MESSAGES[result.reason] || "Sign-in didn't go through — please try again."
    }
  }

  onMount(async () => {
    try {
      await loadGisScript()
      window.google.accounts.id.initialize({
        client_id: getClientId(),
        callback: handleCredentialResponse,
      })
      window.google.accounts.id.renderButton(buttonEl, {
        theme: 'outline', size: 'large', shape: 'pill', text: 'signin_with',
      })
    } catch {
      loadFailed = true
    }
  })
</script>

<!-- id="main-content" keeps the same contract every routed page has —
     tools/screenshot.py waits on this selector for every /exec URL, sign-in
     screen included, rather than needing a special case for this state. -->
<div class="exec-signin" id="main-content">
  <div class="card exec-signin-card">
    <div class="exec-signin-mascot" aria-hidden="true">🐯</div>
    <h1>Board Sign-In</h1>
    <p>Sign in with your Google account to view the board hub.</p>
    <div bind:this={buttonEl} class="exec-signin-button"></div>
    {#if loadFailed}
      <p class="exec-signin-error" role="alert">Couldn't load Google Sign-In — check your connection and reload the page.</p>
    {:else if error}
      <p class="exec-signin-error" role="alert">{error}</p>
    {/if}
  </div>
</div>

<style>
  .exec-signin {
    min-height: 100vh;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--color-bg);
    padding: var(--space-xl);
  }
  .exec-signin-card {
    max-width: 360px;
    width: 100%;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-md);
  }
  .exec-signin-mascot { font-size: 2.5rem; line-height: 1; }
  .exec-signin-card h1 { margin: 0; font-size: 1.2rem; color: var(--brand-black); }
  .exec-signin-card p { margin: 0; font-size: 0.85rem; color: var(--color-text-muted); }
  .exec-signin-button { min-height: 44px; display: flex; align-items: center; justify-content: center; }
  .exec-signin-error { color: var(--color-coral); font-size: 0.8rem; margin: 0; }
</style>
