# Avance 02 traceability — baseline

**No business evidence yet.** All names and priorities below are from the project brief. `—` in RF, CP/CT or SRS means “cannot verify without delivered 1.2”; it does not mean “not applicable”. Planned scenarios are subjects, not official Annex C text or existing tests. None of the rows counts towards completion.

| RF | CU | CP/CT | Priority | Dependency | Expected result | Planned BDD subject | Tests | State | Evidence | SRS page |
|---|---|---|---|---|---|---|---|---|---|---|
| — | CU-01 | — | High | Account/session | Access and logout with effective revocation | Valid, denied and revoked session | Pending | Planned | None | — |
| — | CU-02 | — | High | CU-01 | Accounts administered without losing history or the last active Dirección | Deactivation and protected last account | Pending | Planned | None | — |
| — | CU-04 | — | High | Actor/object authorization | Prior classification requested | Authorized request and denied actor | Pending | Planned | None | — |
| — | CU-05 | — | High | Prior request | Classification resolved and record created | Creation and duplicate prevention | Pending | Planned | None | — |
| — | CU-06 | — | High | Dirección/classification | Direct resolution creation restricted | Direct creation and denial | Pending | Planned | None | — |
| — | CU-07 | — | High | Resolution and CU-16 | Unique period version | Duplicate resolution/year/session | Pending | Planned | None | — |
| — | CU-08 | — | High | Assigned active task/version | Authorized revision-aware edit | Compatible task versus stale revision | Pending | Planned | None | — |
| — | CU-18 | — | High | Account, object and supervision | Tasks assigned and followed | Assignment and scope denial | Pending | Planned | None | — |
| — | CU-19 | — | High | Assigned task | Task reviewed/closed without implicitly certifying content | Closure versus certification | Pending | Planned | None | — |
| — | CU-23 | — | High | Atomic audit/current permissions | Authorized traceability | Global versus object history | Pending | Planned | None | — |
| — | CU-16 | — | Dependency; official priority unverified | Session catalog and certified visibility | Session dependencies; all obligations for full credit | Authorized certified counts | Pending | Partial scope planned | None | — |

Reconcile against original RF, CU, CP, CT, rule tables, alternate flows and Annex C before implementation. Replace each pending link with an executable test path, scenario tags and evidence commit, retaining unsuccessful outcomes as such.
