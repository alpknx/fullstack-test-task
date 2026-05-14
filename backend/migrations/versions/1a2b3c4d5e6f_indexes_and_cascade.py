"""indexes and cascade

Revision ID: 1a2b3c4d5e6f
Revises: 0d6439d2e79f
Create Date: 2026-05-14 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op


revision: str = "1a2b3c4d5e6f"
down_revision: Union[str, Sequence[str], None] = "0d6439d2e79f"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index("ix_files_created_at", "files", ["created_at"])
    op.create_index("ix_files_processing_status", "files", ["processing_status"])

    op.create_index("ix_alerts_file_id", "alerts", ["file_id"])
    op.create_index("ix_alerts_created_at", "alerts", ["created_at"])

    # Replace alerts.file_id FK with ON DELETE CASCADE so deleting a file
    # removes its alert history instead of erroring on referential integrity.
    op.drop_constraint("alerts_file_id_fkey", "alerts", type_="foreignkey")
    op.create_foreign_key(
        "alerts_file_id_fkey",
        "alerts",
        "files",
        ["file_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("alerts_file_id_fkey", "alerts", type_="foreignkey")
    op.create_foreign_key(
        "alerts_file_id_fkey",
        "alerts",
        "files",
        ["file_id"],
        ["id"],
    )

    op.drop_index("ix_alerts_created_at", table_name="alerts")
    op.drop_index("ix_alerts_file_id", table_name="alerts")
    op.drop_index("ix_files_processing_status", table_name="files")
    op.drop_index("ix_files_created_at", table_name="files")
