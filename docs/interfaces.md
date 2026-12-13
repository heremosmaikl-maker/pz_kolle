# Контракты модулей AutoService 0.1.0

Черновик для согласования; имена соответствуют текущему коду.

## Application
Владелец: У1. Код: autoservice/__init__.py.

Операции: `create_app(config=None)`.

Данные и ошибки: Flask app; конфигурация словарём; инициализация БД и регистрация маршрутов.

## Web
Владелец: У1. Код: autoservice/web.py.

Операции: `bp; home(); submit(); confirmation(code); status(); login(); logout(); admin(); change_status(order_id); health()`.

Данные и ошибки: HTTP GET/POST, HTML или JSON; ошибки 400/404, перенаправления 302/303.

## Core
Владелец: У2. Код: autoservice/core.py.

Операции: `load_secret(directory); csrf_token(); check_csrf()`.

Данные и ошибки: Секрет и CSRF-токен — строки; неверный CSRF при POST: HTTP 400.

## Auth
Владелец: У2. Код: autoservice/auth.py.

Операции: `set_password(password); authenticate(password); admin_required(func)`.

Данные и ошибки: Пароль — строка; authenticate возвращает bool; короткий пароль: ValueError.

## Catalog
Владелец: У3. Код: autoservice/catalog.py.

Операции: `list_services()`.

Данные и ошибки: Словарь: название услуги → (цена, описание); возвращается копия.

## Orders
Владелец: У3. Код: autoservice/orders.py.

Операции: `create_order(data); find_order(code); list_orders(query="", status=""); update_status(order_id, status); STATUSES`.

Данные и ошибки: Поля customer, phone, car, service, description; код — строка; некорректные данные или статус: ValueError.

## Stats
Владелец: У4. Код: autoservice/stats.py.

Операции: `summary()`.

Данные и ошибки: Словарь статус → количество; отдельная проверка чисел запланирована.

## Storage
Владелец: У4. Код: autoservice/storage.py.

Операции: `connection(); initialize(); close(_error=None)`.

Данные и ошибки: sqlite3.Connection; схема orders/admin; ошибки SQLite передаются вызывающему коду.
