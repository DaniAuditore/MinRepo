# S4 frontend render test — RED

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

Only `fetch` is stubbed. The success case requires a same-origin `GET /api/health`
and an accessible status derived from the response. GREEN and a browser smoke
against the actual API remain pending; this run does not prove network connectivity.
