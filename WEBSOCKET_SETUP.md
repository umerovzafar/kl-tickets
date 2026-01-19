# Настройка WebSocket для продакшена

## Проблема
После развертывания на сервере WebSocket соединения не работают (ошибка 1006).

## Решение

### 1. Конфигурация Nginx

Скопируйте конфигурацию из `nginx_websocket.conf.example` в ваш файл конфигурации nginx.

**Ключевые моменты для WebSocket:**

```nginx
location /api/v1/ws {
    proxy_pass http://127.0.0.1:8000;
    proxy_http_version 1.1;
    
    # КРИТИЧЕСКИ ВАЖНО для WebSocket:
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    
    # Длинные таймауты для WebSocket:
    proxy_read_timeout 86400;  # 24 часа
    proxy_send_timeout 86400;  # 24 часа
    
    # Отключить буферизацию:
    proxy_buffering off;
}
```

### 2. Проверка конфигурации Nginx

```bash
# Проверить конфигурацию
sudo nginx -t

# Перезагрузить nginx
sudo systemctl reload nginx
# или
sudo service nginx reload
```

### 3. Проверка портов и файрвола

Убедитесь, что:
- FastAPI приложение запущено на порту 8000 (или другом)
- Nginx может подключиться к FastAPI приложению
- Если используется файрвол, порт 80/443 открыт

### 4. Проверка логов

```bash
# Логи Nginx
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log

# Логи вашего приложения
# (зависит от того, как вы запускаете приложение)
```

### 5. Тестирование WebSocket

Используйте инструменты для тестирования:
- Browser DevTools (Network -> WS)
- wscat: `npm install -g wscat` затем `wscat -c wss://testdomen.uz/api/v1/ws?token=YOUR_TOKEN`
- Online WebSocket клиенты

### 6. Альтернативные решения

Если проблема сохраняется:

1. **Проверьте, что FastAPI приложение запущено:**
   ```bash
   # Проверьте процессы
   ps aux | grep uvicorn
   # или
   netstat -tulpn | grep 8000
   ```

2. **Проверьте, что приложение слушает на правильном интерфейсе:**
   ```bash
   # В run.py или команде запуска должно быть:
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

3. **Проверьте SSL сертификаты (если используете HTTPS):**
   - WebSocket через HTTPS должен использовать `wss://` вместо `ws://`
   - Сертификат должен быть валидным

4. **Проверьте CORS настройки:**
   - CORS уже настроен для всех источников в `app/main.py`
   - Но WebSocket не использует CORS напрямую

### 7. Дополнительные настройки для Apache (если используется)

Если вы используете Apache вместо Nginx:

```apache
<Location "/api/v1/ws">
    ProxyPass ws://127.0.0.1:8000/api/v1/ws
    ProxyPassReverse ws://127.0.0.1:8000/api/v1/ws
    
    # Важно для WebSocket
    RewriteEngine on
    RewriteCond %{HTTP:Upgrade} websocket [NC]
    RewriteCond %{HTTP:Connection} upgrade [NC]
    RewriteRule ^/?(.*) "ws://127.0.0.1:8000/$1" [P,L]
</Location>
```

И включите необходимые модули:
```bash
sudo a2enmod proxy
sudo a2enmod proxy_http
sudo a2enmod proxy_wstunnel
sudo a2enmod rewrite
sudo systemctl restart apache2
```

## Частые ошибки

1. **Ошибка 1006 (Abnormal Closure):**
   - Прокси-сервер не настроен для WebSocket
   - Таймауты слишком короткие
   - Отсутствуют заголовки Upgrade и Connection

2. **Ошибка 1008 (Policy Violation):**
   - Проблема с аутентификацией (токен невалидный)
   - Проверьте логи приложения

3. **Соединение устанавливается, но сразу обрывается:**
   - Проблема с таймаутами прокси
   - Увеличьте `proxy_read_timeout` и `proxy_send_timeout`

## Контакты для поддержки

Если проблема не решена, проверьте:
- Логи nginx: `/var/log/nginx/error.log`
- Логи приложения (где вы их настроили)
- Консоль браузера (F12 -> Console/Network)

