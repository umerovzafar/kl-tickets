# Исправление ошибки bcrypt

## Проблема
Ошибка `AttributeError: module 'bcrypt' has no attribute '__about__'` возникает из-за несовместимости `passlib` с новыми версиями `bcrypt`.

## Решение
Заменен `passlib` на прямое использование `bcrypt`.

## Действия для исправления

1. Остановите backend сервер (Ctrl+C)

2. Переустановите зависимости:
```bash
cd backend
pip uninstall passlib -y
pip install bcrypt==4.0.1
```

Или переустановите все зависимости:
```bash
cd backend
pip install -r requirements.txt --upgrade
```

3. Перезапустите сервер:
```bash
python run.py
```

## Что изменилось

- Удален `passlib` из зависимостей
- Используется прямое API `bcrypt` для хеширования паролей
- Обновлен `user_repository_impl.py` для использования `bcrypt` напрямую

## Проверка

После перезапуска попробуйте зарегистрировать пользователя через API или frontend. Ошибка должна исчезнуть.

