# One backend, one frontend, one application database

The React shell makes a same-origin request to `GET /api/health`. The FastAPI response is liveness only. It does not claim that PostgreSQL, authentication, audit or any CU is available.

```text
Browser → Vite development proxy /api → FastAPI
Future business operation → application service → domain rules
                           → SQLAlchemy transaction → PostgreSQL
```

Business modules will own their HTTP adapters, services and persistence, using shared configuration and common error translation where needed. Domain rules do not import FastAPI. Do not introduce empty layers, repositories or modules. PostgreSQL migrations belong to the backend; the UI must never read database credentials.

For future mutations the application service is the transaction owner: authorize actor and object, validate expected revision and invariants, apply change and audit, then commit once. Map known domain errors to stable HTTP responses at the boundary without exposing SQL, stack traces or secrets.

Local development/test databases are separate. SonarQube uses independent storage and is not on the application request path. See the six [decision records](../adr/) and [domain constraints](domain-invariants.md).
