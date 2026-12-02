"""ПР. Анализ журнала входов auth_log.csv."""

from datetime import datetime, timedelta

from store import FMT, compare, load_json, read_csv


# 6.1. Обнаружение подбора пароля

def bruteforce(log, attempts, minutes):
    ip_times = {}

    for record in log:
        if record["result"] == "fail":
            ip = record["ip"]

            moment = datetime.strptime(record["time"], FMT)

            if ip not in ip_times:
                ip_times[ip] = []

            ip_times[ip].append(moment)

    result = []

    limit = timedelta(minutes=minutes)

    for ip, times in ip_times.items():
        times.sort()

        for i in range(len(times) - attempts + 1):
            difference = times[i + attempts - 1] - times[i]

            if difference <= limit:
                result.append(ip)
                break

    return sorted(set(result))


# 6.2. Входы в нерабочее время

def off_hours(log, start, end):
    result = []

    for record in log:
        if record["result"] == "success":
            moment = datetime.strptime(record["time"], FMT)

            if moment.hour < start or moment.hour >= end:
                result.append(record)

    return result


# 6.3. Входы в отключённые учётные записи

def disabled_logins(log, accounts):
    disabled = {
        account["login"]: account["disabled_at"]
        for account in accounts
        if account["disabled_at"]
    }

    result = []

    for record in log:
        if record["result"] == "success":
            login = record["login"]

            if login in disabled:
                login_date = datetime.strptime(
                    record["time"], FMT
                ).date()

                disabled_date = datetime.fromisoformat(
                    disabled[login]
                ).date()

                if login_date >= disabled_date:
                    result.append(record)

    return result


if __name__ == "__main__":
    cfg = load_json("config.json")
    log = read_csv("auth_log.csv")
    acc = read_csv("accounts.csv")

    bf = cfg["bruteforce"]

    compare({
        "IP-адреса с подбором пароля": len(
            bruteforce(log, bf["attempts"], bf["minutes"])
        ),
        "Входы в нерабочее время": len(
            off_hours(log, *cfg["work_hours"])
        ),
        "Входы в отключённые учётные записи": len(
            disabled_logins(log, acc)
        )
    })
