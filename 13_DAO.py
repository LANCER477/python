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
        user_role_id VARCHAR(32) PRIMARY KEY,
        )"""


userDao = UserDao()
userDao._install_roles()
