"""Join the independent identity and records migration histories."""

revision = "0005_integrate_identity_records"
down_revision = ("0003_identity_bootstrap", "0004_records")
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
