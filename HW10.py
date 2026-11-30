from datetime import date, datetime
import mysql.connector


db_ini = {
    "host": "localhost",
    "port": 3306,
    "user": "user_231p",
    "password": "pass_231",
    "database": "python_231",
    "charset": "utf8mb4",
    "collation": "utf8mb4_unicode_ci",
    "use_unicode": True,
}


def parse_date(raw: str) -> date | None:
    raw = raw.strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def main():
    while True:
        raw_date = input("Введіть дату (РРРР-ММ-ДД або ДД.ММ.РРРР): ")
        user_date = parse_date(raw_date)
        if user_date is None:
            print("Некоректна дата. Перевірте формат та існування дати.")
            continue
        break

    year_start = date(user_date.year, 1, 1)
    sql = "SELECT DATEDIFF(%s, %s) AS days"

    db_connection = None
    cursor = None
    try:
        db_connection = mysql.connector.connect(**db_ini)
        cursor = db_connection.cursor(dictionary=True)
        cursor.execute(
            sql,
            (
                user_date.strftime("%Y-%m-%d"),
                year_start.strftime("%Y-%m-%d"),
            ),
        )
        row = cursor.fetchone()
        if isinstance(row, dict):
            days = row["days"]
            print(
                f"Від початку {user_date.year} року "
                f"({year_start.strftime('%d.%m.%Y')}) до "
                f"{user_date.strftime('%d.%m.%Y')} минуло {days} дн."
            )
    except mysql.connector.Error as err:
        print(f"Помилка БД: {err}")
    finally:
        if cursor is not None:
            cursor.close()
        if db_connection is not None:
            db_connection.close()


if __name__ == "__main__":
    main()
