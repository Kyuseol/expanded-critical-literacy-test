"""add ai_response column to questions table

Revision ID: 2f4a6b32c7e9
Revises: 8fc5a2b47910
Create Date: 2024-10-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '2f4a6b32c7e9'
down_revision = '8fc5a2b47910'
branch_labels = None
depends_on = None


def upgrade():
    # Add ai_response column to questions table
    op.add_column('questions', sa.Column('ai_response', sa.Text(), nullable=True))


def downgrade():
    # Remove ai_response column from questions table
    op.drop_column('questions', 'ai_response') 