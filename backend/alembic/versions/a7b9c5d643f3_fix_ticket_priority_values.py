"""Fix ticket priority values

Revision ID: a7b9c5d643f3
Revises: 5174f4d24a27
Create Date: 2026-12-19 11:09:13.890479

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a7b9c5d643f3'
down_revision: Union[str, Sequence[str], None] = '5174f4d24a27'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    connection = op.get_bind()
    old_priority = connection.execute(
        sa.text(
            "SELECT priority FROM tickets "
            "WHERE priority NOT IN ('LOW', 'MEDIUM', 'HIGH', 'URGENT') "
            "LIMIT 1"
        )
    ).scalar()

    if old_priority is not None:
        raise RuntimeError("Existing tickets need an explicit priority mapping.")

    with op.batch_alter_table("tickets") as batch:
        batch.drop_constraint("ticket_priority", type_="check")
        batch.alter_column(
            "priority", existing_type=sa.String(10), type_=sa.String(6)
        )
        batch.create_check_constraint(
            "ticket_priority", "priority IN ('LOW', 'MEDIUM', 'HIGH', 'URGENT')"
        )


def downgrade() -> None:
    connection = op.get_bind()
    if connection.execute(sa.text("SELECT 1 FROM tickets LIMIT 1")).first():
        raise RuntimeError("Cannot restore the old priority constraint with existing tickets.")

    with op.batch_alter_table("tickets") as batch:
        batch.drop_constraint("ticket_priority", type_="check")
        batch.alter_column(
            "priority", existing_type=sa.String(6), type_=sa.String(10)
        )
        batch.create_check_constraint(
            "ticket_priority", "priority IN ('IT', 'FACILITIES', 'HR')"
        )