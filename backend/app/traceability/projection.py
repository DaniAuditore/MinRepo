_PUBLIC_FIELDS = {
    "account.bootstrap": ("source",),
    "account.create": ("role", "active"),
    "account.deactivate": ("active",),
    "cdh_session": (
        "kind",
        "number",
        "year",
        "topic",
        "date_status",
        "starts_on",
        "ends_on",
        "revision",
    ),
    "classification_request": (
        "name",
        "item",
        "context",
        "reference",
        "year",
        "session_id",
        "revision",
        "resolution_id",
    ),
    "resolution.created": ("name", "item", "sensitivity", "request_id"),
    "resolution_version.created": ("resolution_id", "year", "session_id", "work_state"),
    "resolution_version.edited": ("resolution_id", "previous_revision", "revision"),
    "task.assign": (
        "title",
        "description",
        "priority",
        "due_date",
        "assignee_id",
        "supervisor_id",
        "version_id",
        "resolution_id",
        "session_id",
        "state",
    ),
    "task.suspend": ("previous_state", "state"),
    "task.finish": ("previous_state", "state"),
    "task.return": ("previous_state", "state"),
    "task.close": ("previous_state", "state"),
    "tag.create": ("name",),
}
_VERSION_FIELDS = {
    "summary",
    "periodicity",
    "chile_core_group",
    "core_group_composition",
    "state",
    "adopted_nomenclature",
    "historical_draft",
    "historical_draft_reason",
    "co_sponsorship",
    "adoption",
    "chile_vote",
    "vote_reason",
    "institutional_dialogue",
    "institutional_dialogue_reason",
    "tags",
}


def _scalar(value: object) -> bool:
    return value is None or isinstance(value, (str, int, bool))


def _revision_value(field: str, value: object) -> object:
    if _scalar(value):
        return value
    if field == "tags" and isinstance(value, list):
        return [
            {"id": tag["id"], "name": tag["name"]}
            for tag in value
            if isinstance(tag, dict)
            and isinstance(tag.get("id"), str)
            and isinstance(tag.get("name"), str)
        ]
    return None


def public_changes(action: str, changes: dict) -> dict:
    relevant = _PUBLIC_FIELDS.get(
        action, _PUBLIC_FIELDS.get(action.partition(".")[0], ())
    )
    result = {
        name: changes[name]
        for name in relevant
        if name in changes and _scalar(changes[name])
    }
    diff = changes.get("fields")
    if action == "resolution_version.edited" and isinstance(diff, dict):
        result["fields"] = {
            field: {
                side: _revision_value(field, pair.get(side))
                for side in ("before", "after")
            }
            for field, pair in diff.items()
            if field in _VERSION_FIELDS and isinstance(pair, dict)
        }
    return result
