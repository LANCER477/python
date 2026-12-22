import hashlib
import random
import string
import uuid


class UserAccessor :
    def __init__(self, db_connection) :
        self.db_connection = db_connection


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


    def install(self) :
        pass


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
