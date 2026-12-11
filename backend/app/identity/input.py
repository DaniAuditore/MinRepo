from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    field_validator,
)

from app.identity.credentials import NEW_PASSWORD_MIN, PASSWORD_MAX
from app.identity.store import Role

Identifier = Annotated[
    str, StringConstraints(min_length=1, max_length=128, strip_whitespace=True)
]


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)

    identifier: Identifier
    password: SecretStr = Field(min_length=1, max_length=PASSWORD_MAX)

    @field_validator("identifier")
    @classmethod
    def no_null_bytes(cls, value: str) -> str:
        if "\x00" in value:
            raise ValueError("Identificador inválido")
        return value


class NewCredentials(Credentials):
    password: SecretStr = Field(min_length=NEW_PASSWORD_MIN, max_length=PASSWORD_MAX)


class NewAccount(NewCredentials):
    role: Role
