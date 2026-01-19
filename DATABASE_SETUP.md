# Настройка базы данных PostgreSQL

## Требования

- PostgreSQL 12 или выше
- Python 3.8+

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Создание базы данных

1. Подключитесь к PostgreSQL:
```bash
psql -U postgres
```

2. Создайте базу данных:
```sql
CREATE DATABASE tickets;
```

3. (Опционально) Создайте отдельного пользователя:
```sql
CREATE USER tickets_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE tickets TO tickets_user;
```

## Настройка переменных окружения

Создайте файл `.env` в корне проекта `backend/`:

```env
# Database Configuration
DATABASE_TYPE=postgresql
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tickets
DB_USER=postgres
DB_PASSWORD=123456

# Или используйте полный URL:
# DATABASE_URL=postgresql://postgres:123456@localhost:5432/tickets

# Security
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production

# Default Admin
DEFAULT_ADMIN_USERNAME=admin
DEFAULT_ADMIN_EMAIL=admin@kostalegal.com
DEFAULT_ADMIN_PASSWORD=admin123
```

## Инициализация базы данных

При первом запуске приложения таблицы будут созданы автоматически через `init_db()`.

Или можно создать таблицы вручную через Python:

```python
from app.infrastructure.database.base import init_db
init_db()
```

## Проверка подключения

### Быстрая проверка

Запустите скрипт проверки подключения:
```bash
python check_db_connection.py
```

Этот скрипт проверит:
- Подключение к PostgreSQL
- Существование базы данных
- Существующие таблицы

### Проверка при запуске приложения

После запуска приложения проверьте логи - должно быть сообщение:
```
🔌 Connecting to PostgreSQL database: tickets@localhost:5432
✅ PostgreSQL connection successful!
✅ Database initialized
✅ Default admin user created successfully!
```

## Миграции (если используете Alembic)

Если в будущем понадобятся миграции:

```bash
# Инициализация Alembic (если еще не инициализирован)
alembic init alembic

# Создание миграции
alembic revision --autogenerate -m "Initial migration"

# Применение миграций
alembic upgrade head
```

## Устранение проблем

### Ошибка "password authentication failed"

Эта ошибка означает, что пароль для пользователя PostgreSQL неверный.

**Решение:**

1. **Проверьте пароль PostgreSQL:**
   ```bash
   # Windows - попробуйте подключиться через psql
   psql -U postgres
   # Введите пароль, который вы установили при установке PostgreSQL
   ```

2. **Если забыли пароль, сбросьте его:**
   
   **Windows:**
   - Найдите файл `pg_hba.conf` (обычно в `C:\Program Files\PostgreSQL\14\data\`)
   - Измените метод аутентификации на `trust` для localhost:
     ```
     host    all             all             127.0.0.1/32            trust
     ```
   - Перезапустите PostgreSQL
   - Подключитесь без пароля и установите новый:
     ```sql
     ALTER USER postgres WITH PASSWORD 'новый_пароль';
     ```
   - Верните `md5` или `scram-sha-256` в `pg_hba.conf`
   - Перезапустите PostgreSQL

   **Linux/Mac:**
   ```bash
   sudo -u postgres psql
   ALTER USER postgres WITH PASSWORD 'новый_пароль';
   ```

3. **Обновите `.env` файл с правильным паролем:**
   ```env
   DB_PASSWORD=ваш_правильный_пароль
   ```

4. **Проверьте подключение вручную:**
   ```bash
   psql -U postgres -d tickets -h localhost
   ```

### Ошибка подключения

1. Проверьте, что PostgreSQL запущен:
```bash
# Windows
net start postgresql-x64-14
# или проверьте статус
sc query postgresql-x64-14

# Linux/Mac
sudo systemctl status postgresql
```

2. Проверьте параметры подключения в `.env`:
   - `DB_HOST` - должен быть `localhost` или IP адрес сервера
   - `DB_PORT` - обычно `5432`
   - `DB_NAME` - имя базы данных (должна существовать)
   - `DB_USER` - имя пользователя PostgreSQL
   - `DB_PASSWORD` - пароль пользователя

3. Убедитесь, что база данных существует:
```sql
-- Подключитесь к PostgreSQL
psql -U postgres

-- Проверьте список баз данных
\l

-- Если базы нет, создайте её
CREATE DATABASE tickets;
```

4. Проверьте права доступа пользователя к базе данных

### Ошибка "relation does not exist"

Убедитесь, что таблицы созданы. Запустите приложение один раз или выполните `init_db()` вручную.

