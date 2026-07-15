"""merge heads (senha do usuario + pontos_eventos)

Revision ID: f0a1b2c3d4e5
Revises: af8d7394b867, d4e5f6a7b8c9
Create Date: 2026-07-15 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f0a1b2c3d4e5'
down_revision = ('af8d7394b867', 'd4e5f6a7b8c9')
branch_labels = None
depends_on = None


def upgrade():
    pass


def downgrade():
    pass
