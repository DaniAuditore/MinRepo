from app.core.errors import ValidationFailed


def merge_content(previous: dict, changes: dict) -> dict:
    """Validate relationships in the working copy; certification has additional minima."""
    current = {**previous, **changes}
    if current.get("adoption") != "Votación":
        if changes.get("chile_vote") or changes.get("vote_reason"):
            raise ValidationFailed(
                {"chile_vote": "El voto solo corresponde a una adopción por Votación"}
            )
        current.pop("chile_vote", None)
        current.pop("vote_reason", None)
    elif current.get("chile_vote") == "No aplica":
        if not current.get("vote_reason"):
            raise ValidationFailed(
                {"vote_reason": "Explique por qué Chile no participó"}
            )
    elif changes.get("vote_reason"):
        raise ValidationFailed(
            {"vote_reason": "El motivo corresponde al voto No aplica"}
        )
    else:
        current.pop("vote_reason", None)

    for field, reason in [
        ("historical_draft", "historical_draft_reason"),
        ("institutional_dialogue", "institutional_dialogue_reason"),
    ]:
        if current.get(field) == "No disponible":
            if not current.get(reason):
                raise ValidationFailed(
                    {reason: "Explique por qué el contenido no está disponible"}
                )
        else:
            current.pop(reason, None)
    return {name: value for name, value in current.items() if value is not None}
