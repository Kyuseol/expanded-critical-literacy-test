 from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('questions', sa.Column('sub_questions', sa.JSON(), nullable=True))
    op.add_column('questions', sa.Column('sources', sa.JSON(), nullable=True))

def downgrade():
    op.drop_column('questions', 'sub_questions')
    op.drop_column('questions', 'sources')