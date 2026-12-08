import json
import mysql.connector


class UserDao:
    def __init__(self, ini_file: str = "db.json"):
        try:
            with open(ini_file, "r", encoding="utf-8") as file:
                ini_data = json.load(file)
            self.db_connection = mysql.connector.connect(**ini_data)
        except (OSError, mysql.connector.Error) as err:
            print(err)
            raise err

    def _install_users(self):
        sql = """CREATE TABLE IF NOT EXISTS users(
        user_id         CHAR(36)     PRIMARY KEY,
        user_name       VARCHAR(128) NOT NULL,
        user_email      VARCHAR(256) NOT NULL,
        user_created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
        user_deleted_at DATETIME     NULL
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql)
        finally:
            cursor.close()
        print("Install users OK")

    def _install_user_data(self):
        sql = """CREATE TABLE IF NOT EXISTS user_data(
        user_data_id         CHAR(36)     PRIMARY KEY,
        user_id              CHAR(36)     NOT NULL,
        user_data_phone      VARCHAR(32)  NULL,
        user_data_work_email VARCHAR(256) NULL,
        user_data_telegram   VARCHAR(64)  NULL,
        user_data_address    VARCHAR(256) NULL
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql)
        finally:
            cursor.close()
        print("Install user_data OK")

    def _seed_user_data(self):
        sql = """INSERT INTO user_data(
            user_data_id, user_id, user_data_phone,
            user_data_work_email, user_data_telegram, user_data_address)
            VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            user_data_phone      = VALUES(user_data_phone),
            user_data_work_email = VALUES(user_data_work_email),
            user_data_telegram   = VALUES(user_data_telegram),
            user_data_address    = VALUES(user_data_address)"""
        cursor = self.db_connection.cursor()
        try:
            cursor.executemany(
                sql,
                [
                    (
                        "00000000-0000-0000-0000-000000000001",
                        "11111111-1111-1111-1111-111111111111",
                        "+380501234567",
                        "work.admin@example.com",
                        "@admin_tg",
                        "Odesa, Ukraine",
                    ),
                    (
                        "00000000-0000-0000-0000-000000000002",
                        "22222222-2222-2222-2222-222222222222",
                        "+380671112233",
                        "work.user@example.com",
                        "@user_tg",
                        "Kyiv, Ukraine",
                    ),
                ],
            )
            self.db_connection.commit()
        finally:
            cursor.close()
        print("Seed user_data OK")

    def get_user_data(self):
        sql = "SELECT * FROM user_data"
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(sql)
            return cursor.fetchall()
        finally:
            cursor.close()

    def install(self):
        self._install_users()
        self._install_user_data()
        self._seed_user_data()


def main():
    user_dao = UserDao()
    user_dao.install()
    for row in user_dao.get_user_data():
        print(row)


if __name__ == "__main__":
    main()
