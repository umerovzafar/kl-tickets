# Инструкция по миграции базы данных

## Проблема
В базе данных отсутствует столбец `estimated_time` в таблице `tickets`.

## Решение

### Вариант 1: Через psql (рекомендуется)

1. Откройте командную строку или PowerShell
2. Подключитесь к PostgreSQL:
```bash
psql -U postgres -d tickets
```

3. Выполните SQL команду:
```sql
ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100);
```

4. Проверьте, что столбец добавлен:
```sql
\d tickets
```

5. Выйдите из psql:
```sql
\q
```

### Вариант 2: Через Python скрипт

1. Откройте командную строку в папке `backend`
2. Выполните:
```bash
python migrate_estimated_time.py
```

Или:
```bash
python fix_db.py
```

### Вариант 3: Через Python интерактивно

1. Откройте Python в папке `backend`:
```bash
cd backend
python
```

2. Выполните:
```python
from sqlalchemy import text
from app.infrastructure.database.base import SessionLocal

db = SessionLocal()
try:
    db.execute(text("ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100)"))
    db.commit()
    print("✅ Column added successfully")
except Exception as e:
    db.rollback()
    print(f"❌ Error: {e}")
finally:
    db.close()
```

### Вариант 4: Через pgAdmin или другой GUI

1. Откройте pgAdmin или другой PostgreSQL клиент
2. Подключитесь к базе данных `tickets`
3. Выполните SQL запрос:
```sql
ALTER TABLE tickets ADD COLUMN estimated_time VARCHAR(100);
```

## После миграции

После выполнения миграции перезапустите backend сервер:
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Ошибка должна исчезнуть!



