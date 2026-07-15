"""adicionar controle de tentativas de login ao usuario

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-07-15 00:00:02.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('login_falhas', sa.Integer(), nullable=False, server_default='0'))
        batch_op.add_column(sa.Column('login_bloqueado_ate', sa.DateTime(), nullable=True))
        batch_op.alter_column('login_falhas', server_default=None)


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('login_bloqueado_ate')
        batch_op.drop_column('login_falhas')
