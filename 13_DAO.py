import json
import mysql.connector


class UserDao :
    def __init__(self, ini_file:str = "db.json"):
        try:
            with open(ini_file, 'r') as file:
                ini_data = json.load(file)
            self.db_connection = mysql.connector.connect(**ini_data)
        except OSError as err:
            print(err)
            raise err
        except mysql.connector.Error as err:
            print(err)
            raise err

    def _install_roles(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_roles(
        user_role_id          VARCHAR(32)  PRIMARY KEY,
        user_role_description VARCHAR(256) NOT NULL,
        user_role_privileges  CHAR(2)      NOT NULL DEFAULT '00'
        ) ENGINE = InnoDB, DEFAULT CHARSET = utf8mb4, COLLATE utf8mb4_unicode_ci"""
        with self.db_connection.cursor() as cursor:  # pyrefly: ignore[bad-context-manager]
            cursor.execute(sql)
        print("Install user_roles OK")

    def _install_users(self) :
        sql = """CREATE TABLE IF NOT EXISTS users(
        user_id         CHAR(36)     PRIMARY KEY,
        user_name       VARCHAR(128) NOT NULL,
        user_email      VARCHAR(256) NOT NULL,
        user_created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
        user_deleted_at DATETIME     NULL
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        with self.db_connection.cursor() as cursor:  # pyrefly: ignore[bad-context-manager]
            cursor.execute(sql)
        print("Install users OK")

    def _seed_user_roles(self):
        sql = """INSERT INTO user_roles(user_role_id,
            user_role_description, user_role_privileges)
            VALUES (?,?,?)
        ON DUPLICATE KEY UPDATE
            user_role_description = VALUES(user_role_description),
            user_role_privileges  = VALUES(user_role_privileges)"""
        with self.db_connection.cursor(prepared=True) as cursor:  # pyrefly: ignore[bad-context-manager]
            cursor.executemany(sql, [
                ('admin', 'Системний адміністратор', '99')
            ])
        self.db_connection.commit()
        print("Seed user_roles OK")


def main() :
    userDao = UserDao()
    userDao._install_roles()
    userDao._install_users()
    userDao._seed_user_roles()


if __name__ == "__main__":
    main()

'''
Users                 User_Accesses
user_id               user_access_id
user_name             user_id
user_email            user_access_login
user_created_at       user_access_salt
user_deleted_at       user_access_dk
                      user_role_id
User_Roles
user_role_id          User_Tokens
user_role_description user_token_id
user_role_privileges  user_access_id
                      user_token_iat
                      user_token_exp
'''
