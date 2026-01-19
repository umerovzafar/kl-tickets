# Changelog: JWT Authentication Implementation

## Добавлено

### 1. JWT Утилиты (`app/infrastructure/security/jwt.py`)
- `create_access_token()` - создание JWT токенов
- `decode_access_token()` - декодирование и проверка токенов
- Токены выдаются на **24 часа** (настраивается через `JWT_EXPIRE_HOURS`)

### 2. Authentication DTOs (`app/application/dto/auth_dto.py`)
- `RegisterDTO` - DTO для регистрации
- `LoginDTO` - DTO для входа
- `TokenResponseDTO` - DTO для ответа с токеном
- `TokenData` - данные токена

### 3. Authentication Endpoints (`app/presentation/api/v1/routers/auth.py`)
- `POST /api/v1/auth/register` - регистрация с выдачей токена
- `POST /api/v1/auth/login` - вход с выдачей токена
- `GET /api/v1/auth/me` - получение информации о текущем пользователе

### 4. Dependencies для аутентификации (`app/presentation/api/v1/dependencies.py`)
- `get_current_user()` - получение текущего пользователя из токена
- `get_current_active_user()` - получение активного (не заблокированного) пользователя
- `get_admin_user()` - получение администратора (для защищенных endpoints)

### 5. Обновления Use Cases
- Добавлена валидация email домена `@kostalegal.com` в `create_user()`

### 6. Обновления User Endpoints
- Все endpoints теперь требуют аутентификации
- Некоторые endpoints требуют права администратора

## Изменения в конфигурации

### Settings (`app/infrastructure/config/settings.py`)
- `JWT_EXPIRE_HOURS: int = 24` - время жизни токена в часах
- `ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440` - обновлено на 24 часа

## Валидация

### Регистрация
- Email должен быть с доменом `@kostalegal.com`
- Пароль: минимум 8 символов, должна быть хотя бы одна буква и одна цифра
- Логин: минимум 3 символа, только буквы, цифры, подчеркивание и дефис
- Проверка уникальности username и email

## Использование

### Регистрация
```bash
POST /api/v1/auth/register
{
  "username": "user123",
  "email": "user@kostalegal.com",
  "password": "SecurePass123",
  "role": "user"
}
```

### Вход
```bash
POST /api/v1/auth/login
{
  "username": "user123",
  "password": "SecurePass123"
}
```

### Использование токена
```bash
GET /api/v1/auth/me
Headers: Authorization: Bearer <token>
```

## Безопасность

- Пароли хешируются с использованием bcrypt
- JWT токены подписываются секретным ключом
- Токены содержат информацию о пользователе (id, username, role)
- Проверка блокировки аккаунта при каждом запросе
- Роли пользователей: user, it, admin

## Документация

- `API_AUTH.md` - подробное руководство по использованию API аутентификации
- Обновлен `README.md` с информацией об аутентификации

