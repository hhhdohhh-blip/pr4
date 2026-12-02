"""ПР. Аудит учётных записей и прав доступа."""

import sys
from datetime import date

from iam import effective_permissions, new_hires
from store import compare, load_json, read_csv, today


def enabled(account):
    return account["disabled_at"] == ""


def active_accounts(employees, accounts):
    active = {
        e["emp_id"]: e
        for e in employees
        if e["status"] == "active"
    }

    return [
        (a, active[a["emp_id"]])
        for a in accounts
        if enabled(a) and a["emp_id"] in active
    ]


# 4.1. Уволенные с активной учётной записью

def fired_enabled(employees, accounts):
    fired = {
        e["emp_id"]
        for e in employees
        if e["status"] == "fired"
    }

    return [
        a["login"]
        for a in accounts
        if enabled(a) and a["emp_id"] in fired
    ]


# 4.2. Учётные записи без сотрудника

def orphans(employees, accounts):
    employee_ids = {
        e["emp_id"]
        for e in employees
    }

    return [
        a["login"]
        for a in accounts
        if enabled(a)
        and (not a["emp_id"] or a["emp_id"] not in employee_ids)
    ]


# 4.3. Неактивные учётные записи

def inactive(employees, accounts, today_, days):
    result = []

    for account, employee in active_accounts(employees, accounts):
        if account["last_login"]:
            last_date = date.fromisoformat(account["last_login"])

            if (today_ - last_date).days > days:
                result.append(account["login"])

    return result


# 4.4. Лишние права

def excess_rights(employees, accounts, grants, roles):
    result = []

    for account, employee in active_accounts(employees, accounts):
        allowed = set(
            effective_permissions(employee["position"], roles)
        )

        for grant in grants:
            if grant["login"] == account["login"]:
                if grant["permission"] not in allowed:
                    result.append(
                        (account["login"], grant["permission"])
                    )

    return result


# 4.5. Конфликты SoD

def sod_conflicts(employees, accounts, grants, roles):
    result = []

    for account, employee in active_accounts(employees, accounts):
        permissions = {
            g["permission"]
            for g in grants
            if g["login"] == account["login"]
        }

        for conflict in roles["sod_conflicts"]:
            p1, p2 = conflict

            if p1 in permissions and p2 in permissions:
                result.append((account["login"], p1, p2))

    return result


def run_audit():
    cfg = load_json("config.json")
    roles = load_json("roles.json")

    emp = read_csv("hr.csv")
    acc = read_csv("accounts.csv")
    gr = read_csv("grants.csv")

    days = cfg["inactive_days"]

    return {
        "Новые сотрудники без учётной записи": len(
            new_hires(emp, acc)
        ),
        "Уволенные с активной учётной записью": len(
            fired_enabled(emp, acc)
        ),
        "Учётные записи без сотрудника": len(
            orphans(emp, acc)
        ),
        f"Неактивные более {days} дней": len(
            inactive(emp, acc, today(), days)
        ),
        "Лишние права (пар логин-право)": len(
            excess_rights(emp, acc, gr, roles)
        ),
        "Сотрудники с конфликтом SoD": len(
            {c[0] for c in sod_conflicts(emp, acc, gr, roles)}
        )
    }


if __name__ == "__main__":
    compare(
        run_audit(),
        after_fix="--after-fix" in sys.argv
    )
