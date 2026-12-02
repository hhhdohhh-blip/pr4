"""ПР. Исправление нарушений, найденных аудитом."""

from audit import excess_rights, fired_enabled, inactive, orphans
from iam import create_account, new_hires
from store import load_json, log_action, read_csv, today, write_csv


# Отключение учётной записи

def disable_account(accounts, login, reason):
    for account in accounts:
        if account["login"] == login and account["disabled_at"] == "":
            account["disabled_at"] = today().isoformat()

            log_action("disable", login, reason)

            return True

    return False


# Отзыв лишнего права

def revoke(grants, login, permission, reason):
    for grant in grants:
        if (
            grant["login"] == login
            and grant["permission"] == permission
        ):
            grants.remove(grant)

            log_action(
                "revoke",
                login,
                f"{permission}: {reason}"
            )

            return True

    return False


if __name__ == "__main__":
    cfg = load_json("config.json")
    roles = load_json("roles.json")

    emp = read_csv("hr.csv")
    acc = read_csv("accounts.csv")
    gr = read_csv("grants.csv")

    for login in fired_enabled(emp, acc):
        disable_account(acc, login, "сотрудник уволен")

    for login in orphans(emp, acc):
        disable_account(acc, login, "нет сотрудника в hr.csv")

    for login in inactive(emp, acc, today(), cfg["inactive_days"]):
        disable_account(
            acc,
            login,
            f"нет входа более {cfg['inactive_days']} дней"
        )

    for login, permission in excess_rights(emp, acc, gr, roles):
        revoke(
            gr,
            login,
            permission,
            "нет в ролевой модели"
        )

    for employee in new_hires(emp, acc):
        create_account(
            employee,
            acc,
            gr,
            roles,
            cfg["password_policy"]
        )

    write_csv("hr.csv", emp)
    write_csv("accounts.csv", acc)
    write_csv("grants.csv", gr)

    print("Исправления выполнены. Журнал действий: data/audit_log.csv")
