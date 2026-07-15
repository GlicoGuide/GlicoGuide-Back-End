"""adicionar consentimento lgpd ao usuario

Revision ID: a1b2c3d4e5f6
Revises: f0a1b2c3d4e5
Create Date: 2026-07-15 00:00:01.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = 'f0a1b2c3d4e5'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('consentimento_dados', sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column('consentimento_data', sa.DateTime(), nullable=True))
        batch_op.alter_column('consentimento_dados', server_default=None)


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('consentimento_data')
        batch_op.drop_column('consentimento_dados')
