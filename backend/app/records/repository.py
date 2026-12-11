"""PostgreSQL store for F03. Row locks serialize decisions on one request."""

from uuid import UUID

from sqlalchemy import Connection, Row, text

from app.cdh_sessions.domain import CdhSession
from app.cdh_sessions.repository import session_from_row
from app.core.actor import Actor
from app.core.audit import AuditEntry, write_audit
from app.core.sql_actor import load_active_actor
from app.records.domain import (
    ClassificationRequest,
    Decision,
    DecisionKind,
    Period,
    RequestDraft,
    RequestRevision,
    Resolution,
    ResolutionDraft,
    Sensitivity,
    VersionSummary,
)

_REQUEST = (
    "id, author_id, name, item, context, reference, year, session_id, status, revision"
)
_RESOLUTION = (
    "id, name, item, context, reference, sensitivity, lifecycle, locked, request_id"
)
_STATUS = {"aprobar": "Aprobada", "devolver": "Devuelta", "rechazar": "Rechazada"}


def _request(row: Row) -> ClassificationRequest:
    return ClassificationRequest(
        id=row.id,
        author_id=row.author_id,
        name=row.name,
        item=row.item,
        context=row.context,
        reference=row.reference,
        year=row.year,
        session_id=row.session_id,
        status=row.status,
        revision=row.revision,
    )


class SqlRecordsStore:
    def __init__(self, connection: Connection) -> None:
        self.connection = connection

    def _one(self, sql: str, **params: object) -> Row | None:
        return self.connection.execute(text(sql), params).one_or_none()

    def load_active_actor(self, account_id: UUID) -> Actor | None:
        return load_active_actor(self.connection, account_id)

    def record(self, actor_id: UUID, entry: AuditEntry) -> None:
        write_audit(self.connection, actor_id, entry)

    def get_session(self, session_id: UUID) -> CdhSession | None:
        row = self._one(
            "SELECT id, kind, number, year, topic, date_status, starts_on, ends_on, "
            "revision FROM cdh_session WHERE id = :id FOR SHARE",
            id=session_id,
        )
        return None if row is None else session_from_row(row)

    # Classification requests -------------------------------------------------

    def request_by_key(self, key: UUID) -> ClassificationRequest | None:
        row = self._one(
            f"SELECT {_REQUEST} FROM classification_request WHERE operation_key = :key",
            key=key,
        )
        return None if row is None else _request(row)

    def _snapshot(self, request: ClassificationRequest, actor_id: UUID) -> None:
        self.connection.execute(
            text(
                "INSERT INTO classification_request_revision (request_id, revision, "
                "name, item, context, reference, year, session_id, submitted_by) "
                "VALUES (:id, :revision, :name, :item, :context, :reference, :year, "
                ":session_id, :actor)"
            ),
            {**vars(request), "actor": actor_id},
        )

    def insert_request(
        self, draft: RequestDraft, author_id: UUID, key: UUID
    ) -> ClassificationRequest | None:
        row = self._one(
            "INSERT INTO classification_request (operation_key, author_id, name, item, "
            "context, reference, year, session_id) VALUES (:key, :author, :name, "
            ":item, :context, :reference, :year, :session_id) "
            f"ON CONFLICT (operation_key) DO NOTHING RETURNING {_REQUEST}",
            key=key,
            author=author_id,
            **vars(draft),
        )
        if row is None:
            return None
        request = _request(row)
        self._snapshot(request, author_id)
        return request

    def lock_request(self, request_id: UUID) -> ClassificationRequest | None:
        row = self._one(
            f"SELECT {_REQUEST} FROM classification_request WHERE id = :id FOR UPDATE",
            id=request_id,
        )
        return None if row is None else _request(row)

    def get_request(self, request_id: UUID) -> ClassificationRequest | None:
        row = self._one(
            f"SELECT {_REQUEST} FROM classification_request WHERE id = :id",
            id=request_id,
        )
        return None if row is None else _request(row)

    def request_history(
        self, request_id: UUID
    ) -> tuple[tuple[RequestRevision, ...], tuple[Decision, ...]]:
        revisions = self.connection.execute(
            text(
                "SELECT revision, name, item, context, reference, year, session_id, "
                "submitted_at FROM classification_request_revision "
                "WHERE request_id = :id ORDER BY revision"
            ),
            {"id": request_id},
        )
        decisions = self.connection.execute(
            text(
                "SELECT request_revision, decision, observation, decided_by, decided_at "
                "FROM classification_decision WHERE request_id = :id "
                "ORDER BY decided_at, request_revision"
            ),
            {"id": request_id},
        )
        return (
            tuple(RequestRevision(**row._mapping) for row in revisions),
            tuple(Decision(**row._mapping) for row in decisions),
        )

    def list_requests(self, author_id: UUID | None) -> list[ClassificationRequest]:
        rows = self.connection.execute(
            text(
                f"SELECT {_REQUEST} FROM classification_request "
                "WHERE CAST(:author AS uuid) IS NULL OR author_id = :author "
                "ORDER BY created_at, id"
            ),
            {"author": author_id},
        )
        return [_request(row) for row in rows]

    def correct_request(
        self, request_id: UUID, draft: RequestDraft, actor_id: UUID
    ) -> ClassificationRequest:
        row = self._one(
            "UPDATE classification_request SET name = :name, item = :item, "
            "context = :context, reference = :reference, year = :year, "
            "session_id = :session_id, status = 'Pendiente', revision = revision + 1, "
            f"updated_at = now() WHERE id = :id RETURNING {_REQUEST}",
            id=request_id,
            **vars(draft),
        )
        request = _request(row)  # type: ignore[arg-type]
        self._snapshot(request, actor_id)
        return request

    def save_decision(
        self,
        request: ClassificationRequest,
        kind: DecisionKind,
        actor_id: UUID,
        observation: str | None,
        sensitivity: Sensitivity | None,
        period: Period | None,
    ) -> ClassificationRequest:
        self.connection.execute(
            text(
                "INSERT INTO classification_decision (request_id, request_revision, "
                "decision, observation, sensitivity, year, session_id, decided_by) "
                "VALUES (:id, :revision, :decision, :observation, :sensitivity, :year, "
                ":session_id, :actor)"
            ),
            {
                "id": request.id,
                "revision": request.revision,
                "decision": _STATUS[kind],
                "observation": observation,
                "sensitivity": sensitivity,
                "year": period and period.year,
                "session_id": period and period.session_id,
                "actor": actor_id,
            },
        )
        row = self._one(
            "UPDATE classification_request SET status = :status, updated_at = now() "
            f"WHERE id = :id RETURNING {_REQUEST}",
            id=request.id,
            status=_STATUS[kind],
        )
        return _request(row)  # type: ignore[arg-type]

    def approval_of(
        self, request_id: UUID, sensitivity: Sensitivity, period: Period
    ) -> tuple[UUID, UUID] | None:
        row = self._one(
            "SELECT r.id AS resolution_id, v.id AS version_id FROM classification_decision d "
            "JOIN resolution r ON r.request_id = d.request_id "
            "JOIN resolution_version v ON v.resolution_id = r.id "
            "AND v.year = d.year AND v.session_id = d.session_id "
            "WHERE d.request_id = :id AND d.decision = 'Aprobada' "
            "AND d.sensitivity = :sensitivity AND d.year = :year AND d.session_id = :session",
            id=request_id,
            sensitivity=sensitivity,
            year=period.year,
            session=period.session_id,
        )
        return None if row is None else (row.resolution_id, row.version_id)

    # Resolutions and period versions ------------------------------------------

    def insert_resolution(
        self,
        draft: ResolutionDraft,
        actor_id: UUID,
        request_id: UUID | None,
        key: UUID | None,
    ) -> UUID | None:
        row = self._one(
            "INSERT INTO resolution (request_id, operation_key, name, item, context, "
            "reference, sensitivity, created_by) VALUES (:request_id, :key, :name, "
            ":item, :context, :reference, :sensitivity, :actor) "
            "ON CONFLICT DO NOTHING RETURNING id",
            request_id=request_id,
            key=key,
            actor=actor_id,
            **vars(draft),
        )
        return None if row is None else row.id

    def insert_version(
        self, resolution_id: UUID, period: Period, actor_id: UUID
    ) -> UUID | None:
        row = self._one(
            "INSERT INTO resolution_version (resolution_id, year, session_id, "
            "created_by) VALUES (:resolution, :year, :session, :actor) "
            "ON CONFLICT ON CONSTRAINT resolution_version_period DO NOTHING RETURNING id",
            resolution=resolution_id,
            year=period.year,
            session=period.session_id,
            actor=actor_id,
        )
        if row is None:
            return None
        self.connection.execute(
            text(
                "INSERT INTO version_revision (version_id, number, author_id) "
                "VALUES (:version, 1, :actor)"
            ),
            {"version": row.id, "actor": actor_id},
        )
        return row.id

    def _resolutions(
        self, where: str, params: dict[str, object], *, assigned_to: UUID | None = None
    ) -> list[Resolution]:
        rows = self.connection.execute(
            text(
                f"SELECT {_RESOLUTION} FROM resolution WHERE {where} ORDER BY name, id"
            ),
            params,
        ).all()
        if not rows:
            return []
        versions: dict[UUID, list[VersionSummary]] = {row.id: [] for row in rows}
        version_filter = ""
        version_params: dict[str, object] = {"ids": list(versions)}
        if assigned_to is not None:
            version_params["assignee"] = assigned_to
            version_filter = """
                AND EXISTS (
                    SELECT 1 FROM task t WHERE t.assignee_id = :assignee
                    AND t.state IN ('En curso', 'Pendiente de revisión')
                    AND (t.version_id = v.id OR t.resolution_id = v.resolution_id)
                )
            """
        for v in self.connection.execute(
            text(
                "SELECT v.id, v.resolution_id, v.year, v.session_id, v.work_state, "
                "s.kind || ' ' || lpad(s.number::text, 2, '0') || '/' || s.year "
                "AS session_label FROM resolution_version v "
                "JOIN cdh_session s ON s.id = v.session_id "
                "WHERE v.resolution_id = ANY(:ids) "
                f"{version_filter} "
                "ORDER BY v.year, s.starts_on NULLS LAST, v.created_at"
            ),
            version_params,
        ):
            versions[v.resolution_id].append(
                VersionSummary(
                    id=v.id,
                    year=v.year,
                    session_id=v.session_id,
                    session_label=v.session_label,
                    work_state=v.work_state,
                )
            )
        return [
            Resolution(
                id=row.id,
                name=row.name,
                item=row.item,
                context=row.context,
                reference=row.reference,
                sensitivity=row.sensitivity,
                lifecycle=row.lifecycle,
                locked=row.locked,
                request_id=row.request_id,
                versions=tuple(versions[row.id]),
            )
            for row in rows
        ]

    def lock_resolution(self, resolution_id: UUID) -> Resolution | None:
        if (
            self._one(
                "SELECT 1 FROM resolution WHERE id = :id FOR UPDATE", id=resolution_id
            )
            is None
        ):
            return None
        return self.get_resolution(resolution_id)

    def get_resolution(self, resolution_id: UUID) -> Resolution | None:
        found = self._resolutions("id = :id", {"id": resolution_id})
        return found[0] if found else None

    def resolution_by_key(self, key: UUID) -> tuple[Resolution, UUID, Period] | None:
        row = self._one(
            "SELECT r.id, r.created_by, v.year, v.session_id FROM resolution r "
            "JOIN LATERAL (SELECT year, session_id FROM resolution_version "
            "WHERE resolution_id = r.id ORDER BY created_at, id LIMIT 1) v ON TRUE "
            "WHERE r.operation_key = :key",
            key=key,
        )
        if row is None:
            return None
        resolution = self.get_resolution(row.id)
        assert resolution is not None
        return resolution, row.created_by, Period(row.year, row.session_id)

    def list_resolutions(
        self, sensitivities: tuple[Sensitivity, ...]
    ) -> list[Resolution]:
        if not sensitivities:
            return []
        return self._resolutions(
            "sensitivity = ANY(:levels)", {"levels": list(sensitivities)}
        )

    def assigned_resolutions(
        self, account_id: UUID, resolution_id: UUID | None = None
    ) -> list[Resolution]:
        where = """sensitivity = 'baja' AND EXISTS (
            SELECT 1 FROM task t LEFT JOIN resolution_version v ON v.id = t.version_id
            WHERE t.assignee_id = :assignee AND t.state IN ('En curso', 'Pendiente de revisión')
            AND (t.resolution_id = resolution.id OR v.resolution_id = resolution.id)
        )"""
        params: dict[str, object] = {"assignee": account_id}
        if resolution_id is not None:
            where += " AND id = :resolution_id"
            params["resolution_id"] = resolution_id
        return self._resolutions(where, params, assigned_to=account_id)
