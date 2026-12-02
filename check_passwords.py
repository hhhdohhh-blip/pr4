"""ПР. Проверка 1000 сгенерированных паролей."""

from iam import check_password, generate_password
from store import load_json


cfg = load_json("config.json")
policy = cfg["password_policy"]

print("Политика варианта:", policy)

example = generate_password(policy)
print("Пример пароля:", example)

errors = 0

for i in range(1000):
    password = generate_password(policy)

    result = check_password(password, "x.test", policy)

    if result:
        errors += 1

print("Паролей с нарушениями:", errors, "из 1000")
