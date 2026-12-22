# PolicyLens web client

## Local Windows setup

Use [API setup](../API.md#run-on-windows) through encoder preparation. In the activated repository PowerShell window run the following with the exact browser origin.

```powershell
$env:POLICYLENS_LIVE = 'false'
$env:POLICYLENS_ORIGINS = '["http://127.0.0.1:5173"]'
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log --no-proxy-headers
```

In a second PowerShell window from the root use Node 25.3.0 and npm 11.6.2 as tested.

```powershell
Set-Location frontend
npm.cmd ci --ignore-scripts
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open [PolicyLens](http://127.0.0.1:5173). Select Travel & expenses and choose domestic. A clarification followed by a message that answers are unavailable is expected. The UI has no sample-answer fallback. No inference key is required. Avoid personal information. Enter sends and Shift+Enter inserts a line break.

To change the backend origin copy [.env.example](.env.example) to `.env.local` here and set only the public VITE_API_URL origin. Restart Vite or rebuild. All VITE_ values are public. Keep credentials outside this directory. Match the frontend origin in the backend allowlist, including scheme and port.

## Architecture and limitations

[React components](src/main.jsx) render suggestions, messages, a native source dialog and a composer. [CSS](src/style.css) adapts the layout. [HTTP adapter](src/api.js) checks liveness and readiness every 30 seconds. These checks run silently. When a question arrives during startup or a connection problem, the client makes up to three read-only checks before sending. If it cannot connect, the draft or pending choice stays available. Chat submissions are never automatically replayed. A successful readiness check does not establish provider availability or remaining quota. An unavailable provider and exhausted quota can share a 503 response.

Only the current question or one-use reply goes to FastAPI. Pending choices replace the composer. New chat cancels the browser request and clears memory. Server work may continue. Reload loses history. Requests time out after 90 seconds with no automatic retry. Restart the original question after expiration or a non-recoverable follow-up failure.

Markdown supports lists and tables. Raw HTML, remote images and model-provided links are suppressed. The numbered sources use backend metadata and exact PDF paths. View opens a new tab and download uses the attachment route. Page fragment support varies by viewer. Read the excerpt and check the original document.

## Verification

Stop the manual servers first. Use default API settings and installed Chrome or set CHROME_PATH to its executable. The local check uses the existing Windows virtual environment, cached assets and ports 4173 and 8000.

```powershell
npm.cmd test
npm.cmd run build
npm.cmd run test:browser
npm.cmd run test:browser -- --local
```

The final command includes the mocked scenarios and starts a temporary generation-disabled API. Browser fixtures stay in [tests](tests/browser.js). These tests measure interface behavior only. See [engineering evidence](../ENGINEERING_JOURNEY.md#one-use-follow-ups-in-the-browser).

## Manual demonstration before deployment

Keep generation off until separate approval, current Free account verification and fresh ledger headroom. Read [operational limits](../API.md#operational-limits). The server enforces cumulative demo reservations. Use a supervised run with usage checks between requests. Stop if remaining headroom is unknown. Never reset the ledger.

Use fictional questions and New chat between scenarios. These are manual probes, without reference answers.

| Scenario | Question | Inspect |
|---|---|---|
| Direct | How do I report a lost company laptop? | Compare the response with the cited procedure. |
| Conditional | As an intern, can I work remotely during probation? | Check eligibility, conditions and exceptions against the PDF. |
| Clarification | What is my hotel limit? | Choose domestic and follow any remaining prompts. |
| Unsupported | Does Asteron pay for pet grooming? | Check for abstention and unsupported claims. |
| Citation | How do I submit a travel expense claim? | Select a numbered source, check its excerpt, version and page, then view and download the PDF. |

Ask consecutive questions when capacity permits. A temporary limit preserves your input and shows a countdown. Resubmit manually once it ends. A disabled response is an operational check only. Record discrepancies without adjusting the frozen model.
