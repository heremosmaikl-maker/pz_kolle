# Контракты модулей AutoService 1.0.0

Учебная документация версии 1.0.0; исходные контракты сохранены, расширения реализованы и протестированы.

## Application
Владелец: У1. Код: autoservice/__init__.py.

Операции: `create_app(config=None)`.

Данные и ошибки: Flask app; конфигурация словарём; инициализация БД и регистрация маршрутов.

## Web
Владелец: У1. Код: autoservice/web.py.

Операции: `bp; home(); submit(); confirmation(code); status(); login(); logout(); admin(); change_status(order_id); health(); diagnostics()`.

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

Данные и ошибки: Словарь статус → количество; расширенные счётчики проверяются отдельными тестами.

## Storage
Владелец: У4. Код: autoservice/storage.py.

Операции: `connection(); initialize(); close(_error=None)`.

Данные и ошибки: sqlite3.Connection; схема orders/admin; ошибки SQLite передаются вызывающему коду.

## Реализованное расширение интерфейсов — практическая работа №5

Существующие контракты сохраняются. Все восемь операций расширения версии 1.0.0
реализованы в feature-ветках и интегрированы в develop. Заглушки заменены
рабочими реализациями; модульные и интеграционные тесты добавлены.
Роли У1–У4 являются условными до подтверждения состава команды.

| Модуль | Операция | Данные и результат после реализации | Ошибки и ограничения |
|---|---|---|---|
| Storage | `database_health()` | bool; проверка SELECT 1 | False при sqlite3.Error; контекст Flask обязателен |
| Stats | `dashboard_totals()` | dict: total, active, completed, cancelled — целые числа | Ошибки БД передаются вызывающему коду |
| Core | `valid_lookup_code(code)` | bool; строка из 24 символов A–Z, a–z, 0–9, _ и - | False при неправильном типе или формате |
| Auth | `is_admin_session()` | bool; признак администратора в сессии | Контекст запроса Flask обязателен |
| Catalog | `service_exists(name)` | bool; точное название услуги | False при неверном типе или отсутствии |
| Orders | `get_public_status(code)` | dict с service, status, created_at либо None | None для некорректного/неизвестного кода; ошибки БД передаются |
| Application | `configure_release(app)` | Flask app; устанавливает APP_VERSION по умолчанию | Возвращает None, не меняет заданное значение |
| Web | `diagnostics_payload()` | dict: database, totals, version | Без персональных данных; ошибки чтения БД обрабатываются на уровне маршрута |

Порядок интеграции: Storage/Stats → Core/Auth → Catalog/Orders → Application/Web.
Перед слиянием выполняются тесты и просмотр изменений; после слияния — регрессия.

Маршрут GET `/admin/diagnostics` доступен только администратору и возвращает агрегированные данные без персональных сведений. При недоступности БД возвращается HTTP 503; `/health` также сообщает о недоступности через HTTP 503. Проверка SELECT 1 не является проверкой полной целостности БД.
