# Быстрое решение проблемы с паролем PostgreSQL

## Ошибка: "password authentication failed for user postgres"

### Быстрое решение (Windows)

1. **Найдите правильный пароль:**
   - При установке PostgreSQL вы устанавливали пароль для пользователя `postgres`
   - Если забыли пароль, используйте один из методов ниже

2. **Метод 1: Сброс через pgAdmin**
   - Откройте pgAdmin
   - Подключитесь к серверу (если можете)
   - Правой кнопкой на пользователе `postgres` → Properties → Change Password

3. **Метод 2: Сброс через файл конфигурации**

   **Шаг 1:** Найдите файл `pg_hba.conf`
   - Обычно находится в: `C:\Program Files\PostgreSQL\14\data\pg_hba.conf`
   - Или найдите через поиск Windows

   **Шаг 2:** Откройте файл от имени администратора

   **Шаг 3:** Найдите строку:
   ```
   host    all             all             127.0.0.1/32            scram-sha-256
   ```
   
   **Шаг 4:** Временно измените на:
   ```
   host    all             all             127.0.0.1/32            trust
   ```

   **Шаг 5:** Перезапустите PostgreSQL:
   ```bash
   net stop postgresql-x64-14
   net start postgresql-x64-14
   ```

   **Шаг 6:** Подключитесь без пароля и установите новый:
   ```bash
   psql -U postgres
   ```
   ```sql
   ALTER USER postgres WITH PASSWORD 'новый_пароль';
   \q
   ```

   **Шаг 7:** Верните `scram-sha-256` в `pg_hba.conf` и перезапустите PostgreSQL

4. **Обновите `.env` файл:**
   ```env
   DB_PASSWORD=новый_пароль
   ```

5. **Проверьте подключение:**
   ```bash
   python check_db_connection.py
   ```

### Альтернативное решение: Использование другого пользователя

Если не хотите менять пароль postgres, создайте нового пользователя:

```sql
-- Подключитесь к PostgreSQL (если можете)
psql -U postgres

-- Создайте нового пользователя
CREATE USER tickets_user WITH PASSWORD 'ваш_пароль';

-- Создайте базу данных
CREATE DATABASE tickets;

-- Дайте права пользователю
GRANT ALL PRIVILEGES ON DATABASE tickets TO tickets_user;

-- Выйдите
\q
```

Затем обновите `.env`:
```env
DB_USER=tickets_user
DB_PASSWORD=ваш_пароль
```

### Проверка подключения

После настройки проверьте:
```bash
python check_db_connection.py
```

Или попробуйте подключиться вручную:
```bash
psql -U postgres -d tickets -h localhost
```




