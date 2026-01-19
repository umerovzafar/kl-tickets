# Быстрый старт Backend API

## Шаг 1: Установка зависимостей

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

Или используйте скрипт установки:

```bash
cd backend
python setup.py
```

## Шаг 2: Настройка окружения

Создайте файл `.env` в папке `backend/`:

```bash
# Скопируйте .env.example в .env
cp .env.example .env
```

Или создайте файл `.env` вручную с содержимым из `.env.example`.

## Шаг 3: Запуск сервера

```bash
# Вариант 1: Используя run.py
python run.py

# Вариант 2: Используя uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Windows
run.bat

# Linux/Mac
chmod +x run.sh
./run.sh
```

## Шаг 4: Проверка работы

Откройте в браузере:
- API: http://localhost:8000
- Документация: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## Примеры запросов

### Создание пользователя

```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "email": "admin@example.com",
    "password": "admin123",
    "role": "admin"
  }'
```

### Вход в систему

```bash
curl -X POST "http://localhost:8000/api/v1/users/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

### Получение всех пользователей

```bash
curl -X GET "http://localhost:8000/api/v1/users/"
```

## Структура проекта

Проект следует принципам чистой архитектуры:

- `app/domain/` - Доменные сущности и интерфейсы
- `app/application/` - Use cases и DTOs
- `app/infrastructure/` - Реализация репозиториев и конфигурация
- `app/presentation/` - API endpoints

## Проблемы?

1. Убедитесь, что Python 3.9+ установлен
2. Проверьте, что виртуальное окружение активировано
3. Убедитесь, что все зависимости установлены
4. Проверьте файл `.env` на наличие необходимых настроек

