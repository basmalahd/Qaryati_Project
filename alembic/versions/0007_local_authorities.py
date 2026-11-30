"""local authorities (municipality / village council) and villages.local_authority_id

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-29
"""

from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

AUTHORITY_TYPES = "'municipality','village_council','joint_services_council','other'"


def upgrade() -> None:
    op.create_table(
        "local_authorities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name_ar", sa.String(150), nullable=False, unique=True),
        sa.Column("name_en", sa.String(150)),
        sa.Column("authority_type", sa.String(30), nullable=False),
        sa.CheckConstraint(
            f"authority_type IN ({AUTHORITY_TYPES})", name="ck_local_authorities_type"
        ),
    )
    op.add_column(
        "villages",
        sa.Column(
            "local_authority_id",
            sa.Integer(),
            sa.ForeignKey("local_authorities.id", ondelete="RESTRICT"),
        ),
    )
    op.create_index(
        "ix_villages_local_authority_id", "villages", ["local_authority_id"]
    )


def downgrade() -> None:
    op.drop_index("ix_villages_local_authority_id", table_name="villages")
    op.drop_column("villages", "local_authority_id")
    op.drop_table("local_authorities")
