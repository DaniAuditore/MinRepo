import sys
from getpass import GetPassWarning, getpass
from warnings import catch_warnings, simplefilter

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from app.core.database import get_engine
from app.core.errors import DomainError
from app.identity.input import NewCredentials
from app.identity.service import bootstrap_director


def main() -> int:
    if not sys.stdin.isatty():
        print("Se requiere una terminal interactiva.", file=sys.stderr)
        return 1
    try:
        identifier = input("Identificador de Dirección: ")
        with catch_warnings():
            simplefilter("error", GetPassWarning)
            password = getpass("Contraseña inicial: ")
            if password != getpass("Confirme la contraseña: "):
                print("Las contraseñas no coinciden.", file=sys.stderr)
                return 1
        credentials = NewCredentials(identifier=identifier, password=password)
        bootstrap_director(
            get_engine(),
            credentials.identifier,
            credentials.password.get_secret_value(),
        )
    except DomainError as error:
        print(error.message, file=sys.stderr)
        return 1
    except (
        ValidationError,
        GetPassWarning,
        SQLAlchemyError,
        KeyError,
        EOFError,
        KeyboardInterrupt,
    ):
        print("No se pudo confirmar la provisión inicial.", file=sys.stderr)
        return 1
    print("Cuenta inicial de Dirección creada.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
