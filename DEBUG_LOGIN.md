# Диагностика проблемы с логином

## Что было добавлено

Добавлено отладочное логирование для диагностики проблемы с аутентификацией.

## Как использовать

1. Перезапустите backend сервер
2. Попробуйте зарегистрироваться
3. Попробуйте войти
4. Проверьте логи в консоли backend

## Что показывают логи

### При регистрации:
- `Creating user: <username>` - начало создания пользователя
- `Created user: <username>, ID: <id>, Hashed password stored: ...` - пользователь создан
- `Created new UserRepositoryImpl instance` - создан новый экземпляр репозитория

### При логине:
- `Login attempt for username: <username>` - попытка входа
- `Using existing UserRepositoryImpl instance with X users` - используется существующий экземпляр
- `Verifying password for username: <username>` - начало проверки пароля
- `Stored passwords keys: [...]` - список сохраненных паролей
- `Found hashed password: ...` - найден хеш пароля
- `bcrypt.checkpw result: True/False` - результат проверки
- `Password verification result: True/False` - итоговый результат

## Возможные проблемы

1. **"No password found for username"** - пароль не был сохранен при регистрации
2. **"Created new UserRepositoryImpl instance"** при логине - данные теряются (singleton не работает)
3. **"bcrypt.checkpw result: False"** - пароль не совпадает

## Решение

После просмотра логов станет ясно, где проблема. Сообщите, что показывают логи, и я исправлю проблему.

