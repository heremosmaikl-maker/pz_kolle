# AutoService — 0.1.0
Учебный прототип системы приёма заявок на ремонт автомобилей. Локальная демонстрация; не готов к публичной эксплуатации. Используйте вымышленные данные. SQLite и ключ сессии создаются в instance/. Не публикуйте instance/, .venv/, секреты и реальные данные (фильтры Git будут оформлены в работе №4).

Windows PowerShell, из корня проекта:

```powershell
.\.venv\scripts\python.exe -m pip install -r requirements.txt
.\.venv\scripts\python.exe -m flask --app autoservice init-admin
.\.venv\scripts\python.exe -m pytest -q
.\.venv\scripts\python.exe -m flask --app autoservice run --host 127.0.0.1 --port 5000
```

Главная: http://127.0.0.1:5000/ ; администратор: /admin ; диагностика: /health.
Пароль вводится скрыто при init-admin (минимум 10 символов); повторный запуск команды меняет пароль. Остановить сервер: Ctrl+C. В режиме разработки не открывайте сервер наружу.

## Ветки и интеграция (практическая работа №5)

- `main` — стабильная версия; изменения через Pull Request.
- `develop` — общая ветка интеграции.
- `feature/storage-stats`, `feature/core-auth`, `feature/catalog-orders`,
  `feature/application-web` — отдельные задачи по модулям.

Коммиты оформляются в формате `module: описание изменения`. Каждый модуль
проверяется тестами; после слияния запускается полный набор. Контракты новых
операций описаны в `docs/interfaces.md`. При индивидуальной работе ветки
демонстрируют роли условной команды, а не вклад вымышленных авторов.
