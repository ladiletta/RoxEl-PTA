<script>
  import { Router, Route } from 'svelte-routing'
  import ExecShell from './ExecShell.svelte'
  import PublicShell from './PublicShell.svelte'

  export let url = ''
</script>

<Router {url}>
  <Route path="/exec/*" component={ExecShell} />
  <Route path="/*" component={PublicShell} />
</Router>
