"""baseline

Empty on purpose: it creates no table. It gives Alembic a first revision, so that
`alembic upgrade head` records a version and the compose startup proves the migrations ran.
The product tables come from the stories that need them, chained on this revision.

Revision ID: 0001
Revises:
Create Date: 2026-12-04 10:11:02.650977

"""

from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""


def downgrade() -> None:
    """Downgrade schema."""
