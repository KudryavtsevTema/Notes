from alembic import op
import sqlalchemy as sa

def upgrade():
    # 1. Создать новую таблицу с нужным типом поля date
    op.create_table(
        'notes_new',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, nullable=False),
        sa.Column('date', sa.Date, nullable=False),
        sa.Column('content', sa.String, default=""),
    )
    # 2. Скопировать данные (преобразуя date к типу DATE)
    op.execute(
        "INSERT INTO notes_new (id, user_id, date, content) "
        "SELECT id, user_id, date(date), content FROM notes"
    )
    # 3. Удалить старую таблицу
    op.drop_table('notes')
    # 4. Переименовать новую таблицу
    op.rename_table('notes_new', 'notes')

def downgrade():
    # Аналогично, только в обратную сторону (если нужно)
    op.create_table(
        'notes_old',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, nullable=False),
        sa.Column('date', sa.String, nullable=False),
        sa.Column('content', sa.String, default=""),
    )
    op.execute(
        "INSERT INTO notes_old (id, user_id, date, content) "
        "SELECT id, user_id, date, content FROM notes"
    )
    op.drop_table('notes')
    op.rename_table('notes_old', 'notes')