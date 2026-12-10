from alembic import context
from sqlalchemy import Connection

from app.core.database import database_engine


def migrate(connection: Connection | None = None) -> None:
    context.configure(connection=connection, dialect_name="postgresql")
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    migrate()
elif (shared := context.config.attributes.get("connection")) is not None:
    migrate(shared)
else:
    engine = database_engine()
    try:
        with engine.connect() as connection:
            migrate(connection)
    finally:
        engine.dispose()
