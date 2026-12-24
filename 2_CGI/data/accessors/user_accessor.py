import hashlib
import random
import string
import uuid
from data.entities.user import User
from data.entities.user_access import UserAccess


class UserAccessor :
    def __init__(self, db_connection) :
        self.db_connection = db_connection


    def authorize(self, token:str)->UserAccess|None :
        sql = "SELECT * FROM users u " \
            "JOIN user_accesses ua ON u.user_id = ua.user_id " \
            "JOIN user_tokens ut ON ua.user_access_id = ut.user_access_id " \
            "JOIN user_roles ur ON ua.user_role_id = ur.user_role_id " \
            "WHERE ut.user_token_id = %s"
        cursor = self.db_connection.cursor(dictionary=True)
        try :
            cursor.execute(sql, (token,))
            row = cursor.fetchone()
            return UserAccess(row) if row is not None else None
        except Exception as err:
            return err
        finally:
            cursor.close()


    def authenticate(self, login:str, password:str) :
        # паролі у БД не зберігаються, алгоритм KDF частіше за все
        # засобами SQL не відтворюється - одним запитом перевірка
        # не забезпечується.
        # 1. Запит робиться на пошук логіна (через що логін - унікальний)
        # 2. Вилучаються дані про сіль та DK
        # 3. Повторюється розрахунок DK з переданим паролем та
        #    збереженою сіллю. Результат порівнюється зі збереженим DK
        sql = "SELECT * FROM user_accesses WHERE user_access_login = %s"
        cursor = self.db_connection.cursor(dictionary=True)
        try:
            cursor.execute(sql, (login,))
            row = cursor.fetchone()
        finally:
            cursor.close()
        if row is None :
            return None
        dk = self.kdf(password, row['user_access_salt'])
        if dk != row['user_access_dk'] :
            return None

        # генеруємо токен
        token = str(uuid.uuid4())
        sql = """INSERT INTO `user_tokens`
        (`user_token_id`, `user_access_id`)
        VALUES (%s, %s)"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql, (token, row['user_access_id']))
            self.db_connection.commit()
        finally:
            cursor.close()
        return token


    def register(self, name:str, email:str, login:str, password:str) -> User :
        user_id = str(uuid.uuid4())
        access_id = str(uuid.uuid4())
        salt = self.generate_salt(32)
        dk = self.kdf(password, salt)
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO users(user_id, user_name, user_email) VALUES (%s, %s, %s)",
                (user_id, name, email),
            )
            cursor.execute(
                "INSERT INTO user_accesses(user_access_id, user_id, user_access_login, user_access_salt, user_access_dk, user_role_id) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (access_id, user_id, login, salt, dk, "guest"),
            )
            self.db_connection.commit()
        finally:
            cursor.close()
        return User(id=user_id, name=name, email=email)


    def install(self) :
        self.__install_user_roles()
        self.__install_users()
        self.__install_user_accesses()
        self.__install_user_tokens()
        self.__seed_user_roles()
        self.__seed_users()
        self.__seed_user_accesses()


    def generate_salt(self, sym_length:int=32) :
        symbols = string.ascii_letters + string.digits
        return "".join( random.choice(symbols) for _ in range(sym_length) )


    def kdf(self, password:str, salt:str, byte_length:int=16) :
        return hashlib.pbkdf2_hmac("SHA256",
            password.encode(),
            salt.encode(),
            iterations=1000000,
            dklen=byte_length
        ).hex()
        # 128 bit (оцінка 2^10 ~ 1000) 2^128 ~ 1000^(128/10)
        # ~ 10^40
        # Працеємність 1 ПК ~ 3 ГГц х 10 процесорів ~ 3*10^10 ~ 10^11
        # Час на перебір 128 біт ~ 10^40 / 10^11 = 10^29 секунд
        # Рік ~ 3*10^7 ~ 10^8
        # 10^29 / 10^8 = 10^21 років
        # Всі ПК світу ~ 10^10 шт => 10^21 / 10^10 = 10^11 років
        #  роботи всіх ПК світу
        # Символьна оцінка: 1 символ - 64 (6 біт)


    def __install_user_roles(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_roles(
        user_role_id          VARCHAR(32)  PRIMARY KEY,
        user_role_description VARCHAR(256) NOT NULL,
        user_role_privileges  CHAR(2)      NOT NULL DEFAULT '00'
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql)
        finally:
            cursor.close()


    def __install_users(self) :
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


    def __install_user_accesses(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_accesses(
        user_access_id    CHAR(36)     PRIMARY KEY,
        user_id           CHAR(36)     NOT NULL,
        user_access_login VARCHAR(64)  NOT NULL UNIQUE,
        user_access_salt  CHAR(32)     NOT NULL,
        user_access_dk    CHAR(32)     NOT NULL,
        user_role_id      VARCHAR(32)  NOT NULL
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql)
        finally:
            cursor.close()


    def __install_user_tokens(self) :
        sql = """CREATE TABLE IF NOT EXISTS user_tokens(
        user_token_id  CHAR(36) PRIMARY KEY,
        user_access_id CHAR(36) NOT NULL,
        user_token_iat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        user_token_exp DATETIME NOT NULL DEFAULT (NOW() + INTERVAL 1 DAY)
        ) ENGINE = InnoDB,
          DEFAULT CHARSET = utf8mb4,
          COLLATE utf8mb4_unicode_ci"""
        cursor = self.db_connection.cursor()
        try:
            cursor.execute(sql)
        finally:
            cursor.close()


    def __seed_user_roles(self) :
        sql = """INSERT INTO user_roles(user_role_id,
            user_role_description, user_role_privileges)
            VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE
            user_role_description = VALUES(user_role_description),
            user_role_privileges  = VALUES(user_role_privileges)"""
        cursor = self.db_connection.cursor()
        try:
            cursor.executemany(sql, [
                ('admin', 'Системний адміністратор', '99'),
                ('user', 'Користувач', '01'),
                ('guest', 'Самостійно зареєстрований', '00'),
            ])
            self.db_connection.commit()
        finally:
            cursor.close()


    def __seed_users(self) :
        sql = """INSERT IGNORE INTO users(user_id, user_name, user_email)
        VALUES (%s, %s, %s)"""
        cursor = self.db_connection.cursor()
        try:
            cursor.executemany(sql, [
                ('4a837f18-ed64-11f1-832a-62517600596c', 'Administrator', 'root@cgi231.loc'),
                ('6c912b40-ed64-11f1-832a-62517600596c', 'Default User', 'user@cgi231.loc'),
            ])
            self.db_connection.commit()
        finally:
            cursor.close()


    def __seed_user_accesses(self) :
        sql = """INSERT IGNORE INTO user_accesses(
            user_access_id, user_id, user_access_login,
            user_access_salt, user_access_dk, user_role_id)
        VALUES (%s, %s, %s, %s, %s, %s)"""
        root_salt = 'd9f3a7c18e42b65091a4f7c82b3e60d5'
        user_salt = '7b2e91c40a65d83f12e4b907c3a851f6'
        cursor = self.db_connection.cursor()
        try:
            cursor.executemany(sql, [
                (
                    '8f42c19e-ed64-11f1-832a-62517600596c',
                    '4a837f18-ed64-11f1-832a-62517600596c',
                    'root',
                    root_salt,
                    self.kdf('root', root_salt),
                    'admin',
                ),
                (
                    '9a51d20f-ed64-11f1-832a-62517600596c',
                    '6c912b40-ed64-11f1-832a-62517600596c',
                    'user',
                    user_salt,
                    self.kdf('123', user_salt),
                    'user',
                ),
            ])
            self.db_connection.commit()
        finally:
            cursor.close()
