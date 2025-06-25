"""add sub_questions and sources to question

Revision ID: add_subquestions_sources
Revises: 
Create Date: 2023-06-21 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_subquestions_sources'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('questions', sa.Column('sub_questions', sa.JSON(), nullable=True))
    op.add_column('questions', sa.Column('sources', sa.JSON(), nullable=True))


def downgrade():
    op.drop_column('questions', 'sub_questions')
    op.drop_column('questions', 'sources') 