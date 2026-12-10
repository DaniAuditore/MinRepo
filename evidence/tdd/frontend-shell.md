# S4 frontend render test

The shell passed all five component tests. They exercise rendering and the real
health client with a stubbed HTTP boundary; they do **not** prove browser-to-API
connectivity. Infrastructure only, not a CU.

## RED

The empty React component mounted successfully. Both assertions failed on missing
visible behavior, not on an installation, import, or environment error. This is
infrastructure, not a CU.

From `frontend/`, using Node 24.14.1 and npm 11.11.0:

| Command | Observed result |
| --- | --- |
| `npm.cmd ci` | Exit 0; installed 258 packages. |
| `npm.cmd run test -- --run` | Exit 1; Vitest 4.1.12 ran one file, two tests, both failed. |

- `src/App.test.tsx:12`: RTL found no accessible heading in the mounted DOM (`<body><div /></body>`).
- `src/App.test.tsx:23`: RTL found no `status` element after a rejected HTTP request was configured.

After the RED commit, the tests moved to `tests/`. Before implementation,
`npm.cmd run test -- --run` exited 1 (5 of 5 failed): the success case found no
heading and the network, HTTP, payload and JSON error cases found no status.

## GREEN

| Command (from `frontend/`) | Observed result |
| --- | --- |
| `npm.cmd run test -- --run` | Exit 0; all 5 passed. |
| `npm.cmd run coverage` | Exit 0; all 5 passed; generated `coverage/lcov.info`. |
| `npm.cmd run lint` | Exit 0; no diagnostics. |
| `npm.cmd run typecheck` | Exit 0; no diagnostics. |
| `npm.cmd run build` | Exit 0; Vite transformed 30 modules and emitted HTML, CSS and JS in `dist/`. |

**Unit coverage:** lines 17/20 (85%); branches 10/14 (71.42%). The LCOV file
includes all production TS/TSX under `src/`, including the unexecuted `main.tsx`
entry point. No production TS/TSX files are excluded. Static HTML and CSS,
test files, configuration, dependencies and build output are outside the metric.

## Verify the connection separately

With the backend running, start `npm run dev` from `frontend/` and open its
local URL. In the browser network panel, confirm `GET /api/health` returns
HTTP 200 with `{"status":"ok"}` and the screen reads **API disponible**. Stop the
backend and reload: the screen should read **API no disponible**.

The development proxy forwards `/api` to `http://127.0.0.1:8000`. If the local
backend uses another port, set `PSMR_API_PORT` in the dev server process before
launch (integer 1–65535). Only the port changes; the target stays on loopback.
The browser always uses the same-origin path. The production host must route
`/api` separately; the dev proxy is not part of `dist/`.
