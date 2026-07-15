"""criar tabela pontos_eventos

Revision ID: d4e5f6a7b8c9
Revises: c1d2e3f4a5b6
Create Date: 2026-07-01 00:00:01.000000

"""
from alembic import op
import sqlalchemy as sa

revision      = 'd4e5f6a7b8c9'
down_revision = 'c1d2e3f4a5b6'
branch_labels = None
depends_on    = None


def upgrade():
    op.create_table(
        'pontos_eventos',
        sa.Column('id',         sa.Integer(),     nullable=False),
        sa.Column('user_id',    sa.Integer(),     nullable=False),
        sa.Column('evento',     sa.String(50),    nullable=False),
        sa.Column('pontos',     sa.Integer(),     nullable=False),
        sa.Column('created_at', sa.DateTime(),    nullable=True),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
    )


def downgrade():
    op.drop_table('pontos_eventos')
