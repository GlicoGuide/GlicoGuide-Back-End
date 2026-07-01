"""adicionar glicemia_atual_mgdl e peso_prato_g na tabela meals

Revision ID: c1d2e3f4a5b6
Revises: ba8a0c5d04e4
Create Date: 2026-07-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'c1d2e3f4a5b6'
down_revision = 'ba8a0c5d04e4'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('meals', sa.Column('glicemia_atual_mgdl', sa.Float(), nullable=True))
    op.add_column('meals', sa.Column('peso_prato_g', sa.Float(), nullable=True))


def downgrade():
    op.drop_column('meals', 'peso_prato_g')
    op.drop_column('meals', 'glicemia_atual_mgdl')
