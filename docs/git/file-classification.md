# Классификация файлов AutoService

| Тип или путь | Импорт | Обоснование | Механизм |
|---|---|---|---|
| autoservice/*.py | Да | Исходный код | Git |
| autoservice/templates/*.html | Да | Шаблоны | Git |
| autoservice/static/*.css | Да | Стили | Git |
| tests/*.py | Да | Воспроизводимые тесты | Git |
| requirements.txt | Да | Описание зависимостей | Git |
| docs/**/*.md, *.csv, *.txt | Да | Документация и реестр | Git |
| docs/architecture/*.dot, *.svg, *.png | Да | Диаграммы | Git |
| README.md, CONTRIBUTING.md | Да | Инструкции | Git |
| .gitignore, .gitattributes, .gitkeep | Да | Общие настройки и структура | Git |
| .env.example | Да, если потребуется | Только шаблон без секретов | Git |
| .venv/, venv/ | Нет | Восстанавливаемые зависимости | .gitignore |
| __pycache__/, *.pyc, .pytest_cache/ | Нет | Кэш и производные файлы | .gitignore |
| build/, dist/, *.zip | Нет | Результаты сборки | .gitignore / релизы |
| instance/, *.sqlite3, *.db | Нет | Локальные данные | .gitignore / защищённое хранение |
| .env, *.key, *.pem | Нет | Секреты | .gitignore / защищённое хранение |
| logs/, *.log, *.tmp, *.bak | Нет | Журналы и временные файлы | .gitignore |
| .vscode/, .idea/, Thumbs.db | Нет | Локальные настройки и служебные файлы | .gitignore |
| Большие бинарные материалы (при появлении) | По согласованию | Не раздувать историю | Git LFS или вне Git |

Для текущего проекта Git LFS не требуется: в исходном комплекте небольшие текстовые файлы и диаграммы. Перед импортом нужно проверить фактический состав файлов.
