# Jurista frontend

React and Vite workspace for the [Jurista application](../README.md). Firebase Hosting serves the marketing pages and the chat experience.

## Development

Use Node.js 22 or newer. From `frontend/`:

```sh
npm ci
npm run dev
```

Open `http://localhost:3000/chat`. The current frontend resolves `localhost` and `127.0.0.1` to the Flask service at `http://localhost:5000`. Start that service using the [backend runbook](../backend/README.md#local-setup). Deployed builds use the Render URL configured in [`src/lib/constants.js`](src/lib/constants.js).

## Account configuration

Copy [`.env.example`](.env.example) to `.env.local` when working on sign-in or cross-device history.

| Variable | Use |
| --- | --- |
| `VITE_SUPABASE_URL` | Supabase project URL, matching the backend environment. |
| `VITE_SUPABASE_PUBLISHABLE_KEY` | Browser-safe publishable or legacy anon key. |
| `VITE_SUPABASE_ALLOW_SIGNUP` | Defaults to `false`. Enable only after configuring confirmation emails and allowed redirects. |

Vite injects `VITE_*` values into the browser bundle at build time. Keep server credentials in the Flask environment. With account configuration omitted, the guest workspace is available.

## Workspace behavior

- `useThreads` manages guest threads in browser storage and migrates the legacy `nyaya_*` keys.
- `useAuth` tracks the Supabase session. `useCloudThreads` loads account-owned threads and messages from Supabase. A user switch remounts the workspace, and signing out returns to the guest history.
- `useChat` chooses the authenticated saved-chat API for account turns or the existing guest chat paths. The composer supports extracted document context and optional live search.
- The UI renders response Markdown and citation links using `MessageBubble` and `SourceChips`. Reviewed FAQ hits use the same message layout.

[API contracts](../backend/README.md#api-reference) · [Storage details](../docs/memory.md)

## Build and deploy

Run `npm run build` from `frontend/`. To preview the build locally, use `npm run preview`. After verifying the JS bundle has the intended account configuration, deploy from the repository root:

```sh
firebase deploy --only hosting --project jurista408
```

[`firebase.json`](../firebase.json) serves `frontend/dist` and rewrites application routes to `index.html`. Verify the public [chat route](https://jurista408.web.app/chat), a guest FAQ, and sign-in plus reload with a provisioned account after deploying. Use the [demo checklist](../docs/demonstration_flow.md) for cross-device and deletion checks.
