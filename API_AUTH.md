# API Authentication Guide

## Обзор

API использует JWT (JSON Web Tokens) для аутентификации. Токены выдаются на **24 часа** и должны передаваться в заголовке `Authorization` для защищенных endpoints.

## Endpoints

### 1. Регистрация

**POST** `/api/v1/auth/register`

Регистрирует нового пользователя и возвращает JWT токен.

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john.doe@kostalegal.com",
  "password": "SecurePass123",
  "role": "user"
}
```

**Валидация:**
- `username`: минимум 3 символа, только буквы, цифры, подчеркивание и дефис
- `email`: должен быть с доменом `@kostalegal.com`
- `password`: минимум 8 символов, должна быть хотя бы одна буква и одна цифра
- `role`: `user`, `it`, или `admin` (по умолчанию `user`)

**Response (201 Created):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "username": "john_doe",
    "email": "john.doe@kostalegal.com",
    "role": "user",
    "blocked": false
  }
}
```

**Ошибки:**
- `400 Bad Request`: Неверные данные или пользователь уже существует
- `400 Bad Request`: Email должен быть с доменом @kostalegal.com

### 2. Вход в систему

**POST** `/api/v1/auth/login`

Аутентифицирует пользователя и возвращает JWT токен.

**Request Body:**
```json
{
  "username": "john_doe",
  "password": "SecurePass123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "username": "john_doe",
    "email": "john.doe@kostalegal.com",
    "role": "user",
    "blocked": false
  }
}
```

**Ошибки:**
- `401 Unauthorized`: Неверный логин или пароль
- `403 Forbidden`: Аккаунт заблокирован

### 3. Получить информацию о текущем пользователе

**GET** `/api/v1/auth/me`

Возвращает информацию о текущем аутентифицированном пользователе.

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "username": "john_doe",
  "email": "john.doe@kostalegal.com",
  "role": "user",
  "blocked": false
}
```

**Ошибки:**
- `401 Unauthorized`: Токен отсутствует или неверен
- `403 Forbidden`: Аккаунт заблокирован

## Использование токена

После получения токена, включите его в заголовок `Authorization` для всех защищенных запросов:

```
Authorization: Bearer <access_token>
```

### Пример с curl

```bash
# Регистрация
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john.doe@kostalegal.com",
    "password": "SecurePass123",
    "role": "user"
  }'

# Вход
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "SecurePass123"
  }'

# Использование токена
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer <access_token>"
```

### Пример с JavaScript (fetch)

```javascript
// Регистрация
const registerResponse = await fetch('http://localhost:8000/api/v1/auth/register', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'john_doe',
    email: 'john.doe@kostalegal.com',
    password: 'SecurePass123',
    role: 'user'
  })
});

const { access_token } = await registerResponse.json();

// Использование токена
const meResponse = await fetch('http://localhost:8000/api/v1/auth/me', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});

const userData = await meResponse.json();
```

## Защищенные endpoints

Следующие endpoints требуют аутентификации:

- `GET /api/v1/users/` - Получить всех пользователей
- `GET /api/v1/users/{user_id}` - Получить пользователя по ID
- `PUT /api/v1/users/{user_id}` - Обновить пользователя (только admin)
- `DELETE /api/v1/users/{user_id}` - Удалить пользователя (только admin)
- `POST /api/v1/users/` - Создать пользователя (только admin)

## Роли пользователей

- **user**: Обычный пользователь
- **it**: Пользователь IT отдела
- **admin**: Администратор (полный доступ)

## Время жизни токена

Токены действительны в течение **24 часов** (86400 секунд). После истечения срока действия необходимо повторно войти в систему.

## Обработка ошибок

### 401 Unauthorized
Токен отсутствует, неверен или истек. Необходимо повторно войти в систему.

### 403 Forbidden
- Аккаунт заблокирован
- Недостаточно прав для выполнения операции

## Безопасность

1. **Храните токены безопасно**: Не храните токены в localStorage для продакшена, используйте httpOnly cookies
2. **HTTPS**: Всегда используйте HTTPS в продакшене
3. **Секретные ключи**: Измените `SECRET_KEY` и `JWT_SECRET_KEY` в `.env` для продакшена
4. **Валидация email**: Email должен быть с доменом `@kostalegal.com`

