# Артефакты модулей

| Модуль | Владелец | Код | Контракт | Тесты (существующие) |
| --- | --- | --- | --- | --- |
| Application | У1 | autoservice/__init__.py | docs/interfaces.md → Application | tests/test_app.py: test_home, test_health |
| Web | У1 | autoservice/web.py | docs/interfaces.md → Web | tests/test_app.py: test_home, test_full_workflow |
| Core | У2 | autoservice/core.py | docs/interfaces.md → Core | tests/test_app.py: test_csrf |
| Auth | У2 | autoservice/auth.py | docs/interfaces.md → Auth | tests/test_app.py: test_admin_protected, test_full_workflow |
| Catalog | У3 | autoservice/catalog.py | docs/interfaces.md → Catalog | tests/test_app.py: test_home, test_create_order |
| Orders | У3 | autoservice/orders.py | docs/interfaces.md → Orders | tests/test_app.py: test_create_order, test_bad_phone, test_full_workflow |
| Stats | У4 | autoservice/stats.py | docs/interfaces.md → Stats | tests/test_app.py: test_full_workflow (косвенно) |
| Storage | У4 | autoservice/storage.py | docs/interfaces.md → Storage | tests/test_app.py: test_health, test_full_workflow |

Тесты общие, не восемь независимых модульных тестов. Для Stats отдельная проверка чисел запланирована.
