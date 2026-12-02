# Практическая работа №4 — IAM на Python

**Студент:** Хахазов Руслан Нуридинович  
**Вариант:** 17  
**Организация:** Страховая компания

## Цель работы

Изучение управления учётными записями, ролевой модели RBAC,
парольной политики и аудита прав доступа.

## Файлы проекта

- make_data.py — генерация исходных данных.
- store.py — чтение и запись файлов.
- iam.py — создание логинов, паролей и учётных записей.
- check_passwords.py — проверка 1000 паролей.
- audit.py — аудит прав доступа.
- fix.py — исправление нарушений.
- logwatch.py — анализ журнала входов.
- role_matrix.csv — матрица ролей и разрешений.
- .gitignore — исключение временных данных.

## Порядок запуска

1. python3 make_data.py
2. python3 check_passwords.py
3. python3 iam.py
4. python3 make_data.py
5. python3 audit.py
6. python3 make_data.py
7. python3 fix.py
8. python3 audit.py --after-fix
9. python3 logwatch.py

При каждом запуске make_data.py вводить вариант 17.

## Используемые технологии

- Python 3.12+
- CSV
- JSON
- Git
- GitHub
