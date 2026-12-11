# 008 — Keep uncertain task progress identity in the current tab

**Status:** implemented in F11. **Scope:** CU-18, RF-18.3/4, CP-18-01. This amends the F10 retry limitation recorded in the [integration evidence](../../evidence/integration/release-hardening.md).

Write one operation UUID per account, task and progress action in `sessionStorage` before sending the request. Keep it through an uncertain response, remount and reload. The retry UI asks for the original note; neither the note nor a hash of it, authentication material, or the account role is stored. A different signed-in account has a separate namespace. Logout retains the opaque unresolved operation for a later login of the **same** account in the same tab. Confirmation clears it so a subsequent advance with identical text is a separate operation. If local storage is inaccessible before submitting, the app cannot safely establish a reloadable identity and does not send the progress request.

The server still serializes on the task and checks role, current assignment and the unique key enforced by `0009_task_progress_key`. It replays the committed result for identical input and rejects different input for a committed key. A conflict refreshes authorized history before discarding pending metadata; denials hide the detail. There is no guarantee after closing the tab or across multiple tabs, browsers or devices.

[F11 regression and observed browser replay](../../evidence/tdd/f11-local.md).
