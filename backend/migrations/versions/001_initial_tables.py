"""Initial tables migration

Revision ID: 001_initial
Revises: 
Create Date: 2026-10-29 11:45:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Tables are auto-managed by SQLAlchemy Base.metadata.create_all on startup
    pass


def downgrade():
    pass

