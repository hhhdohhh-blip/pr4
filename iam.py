"""ПР. Учётные записи: логины, пароли, роли, создание учётных записей."""

import csv
import secrets
import string

from store import load_json, log_action, read_csv, today, write_csv


TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e",
    "ё": "e", "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k",
    "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya", "ә": "a", "ғ": "g", "қ": "k",
    "ң": "n", "ө": "o", "ұ": "u", "ү": "u", "һ": "h", "і": "i"
}

COMMON_PASSWORDS = {
    "password", "qwerty", "123456", "12345678", "admin",
    "welcome", "p@ssw0rd", "qwerty123", "iloveyou", "1q2w3e4r"
}


# ЗАДАНИЕ 1. Транслитерация

def translit(text):
    result = ""

    for char in text.lower():
        if char in TRANSLIT:
            result += TRANSLIT[char]
        elif "a" <= char <= "z" or char.isdigit():
            result += char

    return result


# ЗАДАНИЕ 1. Создание уникального логина

def make_login(fullname, existing):
    surname, name = fullname.split()

    base = translit(name[0]) + "." + translit(surname)

    login = base
    number = 2

    while login in existing:
        login = base + str(number)
        number += 1

    return login


# ЗАДАНИЕ 1. Поиск новых сотрудников

def new_hires(employees, accounts):
    existing_ids = {
        account["emp_id"]
        for account in accounts
        if account["emp_id"]
    }

    return [
        employee
        for employee in employees
        if employee["status"] == "active"
        and employee["emp_id"] not in existing_ids
    ]


# ЗАДАНИЕ 2. Проверка пароля

def check_password(password, login, policy):
    errors = []

    if len(password) < policy["min_length"]:
        errors.append("LENGTH")

    classes = 0

    if any(c.islower() for c in password):
        classes += 1

    if any(c.isupper() for c in password):
        classes += 1

    if any(c.isdigit() for c in password):
        classes += 1

    if any(not c.isalnum() for c in password):
        classes += 1

    if classes < policy["min_classes"]:
        errors.append("CLASSES")

    surname = login.split(".")[-1]
    surname = surname.rstrip("0123456789")

    if len(surname) >= 3 and surname.lower() in password.lower():
        errors.append("LOGIN")

    if password.lower() in COMMON_PASSWORDS:
        errors.append("COMMON")

    return errors


# ЗАДАНИЕ 2. Генерация надёжного пароля

def generate_password(policy):
    length = max(policy["min_length"], 12)

    lowercase = string.ascii_lowercase
    uppercase = string.ascii_uppercase
    digits = string.digits
    special = "!@#$%^&*_-+="

    password = [
        secrets.choice(lowercase),
        secrets.choice(uppercase),
        secrets.choice(digits),
        secrets.choice(special)
    ]

    all_chars = lowercase + uppercase + digits + special

    for i in range(length - 4):
        password.append(secrets.choice(all_chars))

    secrets.SystemRandom().shuffle(password)

    return "".join(password)


# ЗАДАНИЕ 3. Получение прав должности

def effective_permissions(position, roles):
    permissions = set()

    for role in roles["positions"][position]:
        permissions.update(roles["roles"][role])

    return sorted(permissions)


# ЗАДАНИЕ 3. Создание матрицы ролей

def write_role_matrix(roles, path="role_matrix.csv"):
    all_permissions = sorted({
        permission
        for role_permissions in roles["roles"].values()
        for permission in role_permissions
    })

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(["position"] + all_permissions)

        for position in roles["positions"]:
            permissions = effective_permissions(position, roles)

            row = [position]

            for permission in all_permissions:
                if permission in permissions:
                    row.append("+")
                else:
                    row.append("")

            writer.writerow(row)


# ЗАДАНИЕ 3. Создание учётной записи

def create_account(emp, accounts, grants, roles, policy):
    existing = {
        account["login"]
        for account in accounts
    }

    login = make_login(emp["fullname"], existing)
    password = generate_password(policy)

    accounts.append({
        "login": login,
        "emp_id": emp["emp_id"],
        "created": today().isoformat(),
        "last_login": "",
        "disabled_at": ""
    })

    permissions = effective_permissions(emp["position"], roles)

    for permission in permissions:
        grants.append({
            "login": login,
            "permission": permission
        })

    log_action(
        "create",
        login,
        f"{emp['fullname']}, {emp['position']}"
    )

    return login, password


if __name__ == "__main__":
    cfg, roles = load_json("config.json"), load_json("roles.json")

    employees, accounts, grants = (
        read_csv("hr.csv"),
        read_csv("accounts.csv"),
        read_csv("grants.csv")
    )

    write_role_matrix(roles)

    for emp in new_hires(employees, accounts):
        login, pw = create_account(
            emp, accounts, grants, roles, cfg["password_policy"]
        )
        print(f"{emp['emp_id']} {emp['fullname']:<25} {login:<16} {pw}")

    write_csv("accounts.csv", accounts)
    write_csv("grants.csv", grants)
