# Инструкция по настройке Backend проекта

## ✅ Что уже сделано

1. ✅ Создана структура проекта по принципам чистой архитектуры
2. ✅ Настроены все слои (Domain, Application, Infrastructure, Presentation)
3. ✅ Созданы базовые сущности (User, Ticket, InventoryItem)
4. ✅ Реализован API для работы с пользователями
5. ✅ Настроена конфигурация через .env
6. ✅ Добавлены скрипты для запуска

## 📋 Следующие шаги

### 1. Установка Python зависимостей

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac  
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Создание файла .env

Создайте файл `.env` в папке `backend/` на основе `.env.example`:

```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

Или создайте вручную файл `.env` со следующим содержимым:

```env
APP_NAME=Tickets System API
APP_VERSION=1.0.0
DEBUG=True
API_V1_PREFIX=/api/v1
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
DATABASE_URL=sqlite:///./tickets.db
DATABASE_TYPE=sqlite
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_SECRET_KEY=your-jwt-secret-key-change-in-production
JWT_ALGORITHM=HS256
```

### 3. Запуск сервера

```bash
# Вариант 1: Используя run.py
python run.py

# Вариант 2: Используя uvicorn напрямую
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Проверка работы

Откройте в браузере:
- **API**: http://localhost:8000
- **Документация Swagger**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Тестирование API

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

## 📁 Структура проекта

```
backend/
├── app/
│   ├── domain/              # Доменный слой
│   │   ├── entities/        # Сущности
│   │   └── repositories/    # Интерфейсы репозиториев
│   ├── application/         # Слой приложения
│   │   ├── use_cases/      # Use cases
│   │   └── dto/            # DTOs
│   ├── infrastructure/     # Инфраструктурный слой
│   │   ├── database/       # База данных
│   │   ├── repositories/   # Реализация репозиториев
│   │   └── config/         # Конфигурация
│   ├── presentation/       # Слой представления
│   │   └── api/           # API endpoints
│   └── main.py            # Точка входа
├── requirements.txt
├── .env.example
├── run.py
└── README.md
```

## ⚠️ Важные замечания

1. **Виртуальное окружение**: Всегда используйте виртуальное окружение для изоляции зависимостей
2. **Секретные ключи**: В продакшене обязательно измените SECRET_KEY и JWT_SECRET_KEY
3. **База данных**: Сейчас используется in-memory хранилище. Для продакшена настройте реальную БД
4. **CORS**: Настройте CORS_ORIGINS для вашего фронтенда

## 🔧 Решение проблем

### Ошибка импорта модулей

Убедитесь, что вы находитесь в папке `backend/` и виртуальное окружение активировано.

### Порт занят

Измените порт в `run.py` или используйте другой порт:
```bash
uvicorn app.main:app --reload --port 8001
```

### Ошибки зависимостей

Убедитесь, что все зависимости установлены:
```bash
pip install -r requirements.txt
```

## 📚 Дополнительная информация

- Полная документация: `README.md`
- Быстрый старт: `QUICKSTART.md`
- API документация: http://localhost:8000/docs (после запуска)

