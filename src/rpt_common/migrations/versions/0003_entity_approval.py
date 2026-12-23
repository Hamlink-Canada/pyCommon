"""Add shared Entity approval state; new Entities default to pending."""

import sqlalchemy as sa
from alembic import op

revision = "0003_entity_approval"
down_revision = "0002_shared_entities"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("entities") as batch:
        batch.add_column(
            sa.Column("approval_status", sa.String(16), nullable=False, server_default="pending")
        )
        batch.create_check_constraint(
            "valid_entity_approval_status",
            "approval_status IN ('pending', 'approved', 'rejected', 'suspended')",
        )


def downgrade():
    with op.batch_alter_table("entities") as batch:
        batch.drop_constraint("valid_entity_approval_status", type_="check")
        batch.drop_column("approval_status")
